#!/usr/bin/env python3
"""
p01_align_poses.py — Étape 3 du pipeline P01.

Aligne les poses MASt3R (SfM, frame arbitraire) sur les poses RTAB-Map
(frame map) via l'algorithme de Procrustes avec échelle (Umeyama Sim3).

Produit override_poses.json compatible avec refusion_hires.py --override-poses.

Usage:
    python tools/p01_align_poses.py Results_frames_magician/20/05_18h33/mast3r_frames/

Entrées (dans frames_dir) :
    mast3r_poses.json   — produit par p01_run_mast3r.py
    frame_mapping.json  — produit par p01_extract_frames.py

Sortie (dans frames_dir) :
    override_poses.json — {depth_path → {translation, quaternion}} prêt pour --override-poses
    alignment_report.json — résidus, échelle, etc.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np


# ---------------------------------------------------------------------------
# Géométrie
# ---------------------------------------------------------------------------

def umeyama(src: np.ndarray, dst: np.ndarray):
    """
    Sim3 alignment (Umeyama 1991) : dst ≈ s * R @ src + t

    src, dst : (N, 3) float64, correspondances ordonnées
    Returns : s (float), R (3x3), t (3,)
    """
    n = src.shape[0]
    assert n >= 3, "Il faut au moins 3 correspondances"

    mu_src = src.mean(0)
    mu_dst = dst.mean(0)
    src_c = src - mu_src
    dst_c = dst - mu_dst

    var_src = np.sum(src_c ** 2) / n

    H = dst_c.T @ src_c / n
    U, S, Vt = np.linalg.svd(H)

    # Corriger le signe si det < 0 (réflexion → pas une rotation)
    sign = np.linalg.det(U @ Vt)
    D = np.diag([1.0, 1.0, np.sign(sign)])

    R = U @ D @ Vt
    s = float(np.trace(D @ np.diag(S)) / var_src)
    t = mu_dst - s * R @ mu_src

    return s, R, t


def apply_sim3_to_c2w(T_c2w: np.ndarray, s: float, R_align: np.ndarray, t_align: np.ndarray) -> np.ndarray:
    """
    Applique la similarité (s, R_align, t_align) à une matrice cam-to-world 4x4.

    Nouvelle pose = S @ T_c2w   avec   S = [[s*R_align, t_align], [0,0,0,1]]
    - Rotation de la caméra : R_aligned = R_align @ R_mast3r
    - Centre caméra        : c_aligned  = s * R_align @ c_mast3r + t_align
    """
    T_out = np.eye(4, dtype=np.float64)
    R_c2w = T_c2w[:3, :3]
    t_c2w = T_c2w[:3, 3]
    T_out[:3, :3] = R_align @ R_c2w
    T_out[:3, 3] = s * R_align @ t_c2w + t_align
    return T_out


def rot_to_quat(R: np.ndarray) -> list:
    """Rotation matrix → quaternion [qx, qy, qz, qw]."""
    trace = R[0, 0] + R[1, 1] + R[2, 2]
    if trace > 0:
        s = 0.5 / math.sqrt(trace + 1.0)
        w = 0.25 / s
        x = (R[2, 1] - R[1, 2]) * s
        y = (R[0, 2] - R[2, 0]) * s
        z = (R[1, 0] - R[0, 1]) * s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = 2.0 * math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])
        w = (R[2, 1] - R[1, 2]) / s
        x = 0.25 * s
        y = (R[0, 1] + R[1, 0]) / s
        z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = 2.0 * math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2])
        w = (R[0, 2] - R[2, 0]) / s
        x = (R[0, 1] + R[1, 0]) / s
        y = 0.25 * s
        z = (R[1, 2] + R[2, 1]) / s
    else:
        s = 2.0 * math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1])
        w = (R[1, 0] - R[0, 1]) / s
        x = (R[0, 2] + R[2, 0]) / s
        y = (R[1, 2] + R[2, 1]) / s
        z = 0.25 * s
    return [x, y, z, w]


# ---------------------------------------------------------------------------
# Pipeline principal
# ---------------------------------------------------------------------------

def align(frames_dir: Path) -> None:
    # -- Charger les fichiers d'entrée
    mast3r_path = frames_dir / "mast3r_poses.json"
    mapping_path = frames_dir / "frame_mapping.json"

    for p in (mast3r_path, mapping_path):
        if not p.exists():
            sys.exit(f"Fichier introuvable : {p}")

    with open(mast3r_path) as f:
        mast3r = json.load(f)
    with open(mapping_path) as f:
        mapping = json.load(f)

    images_mast3r = mast3r["images"]       # noms de fichiers frame_XXXX.jpg
    poses_flat = mast3r["poses_c2w"]       # liste de listes de 16 floats

    if len(images_mast3r) != len(poses_flat):
        sys.exit("Incohérence mast3r_poses.json : len(images) != len(poses_c2w)")

    # -- Correspondance : nom image → entrée frame_mapping
    name_to_mapping = {e["extracted_name"]: e for e in mapping}

    # -- Construire les correspondances ordonnées
    centers_mast3r = []   # centres caméra dans frame MASt3R
    centers_rtabmap = []  # centres caméra dans frame map (RTAB-Map)
    valid_indices = []    # indices dans images_mast3r

    for i, img_name in enumerate(images_mast3r):
        if img_name not in name_to_mapping:
            print(f"  [!] image MASt3R sans correspondance mapping : {img_name}")
            continue
        entry = name_to_mapping[img_name]
        T_c2w = np.array(poses_flat[i], dtype=np.float64).reshape(4, 4)
        centers_mast3r.append(T_c2w[:3, 3])
        centers_rtabmap.append(np.array(entry["translation"], dtype=np.float64))
        valid_indices.append(i)

    n_valid = len(valid_indices)
    print(f"  {n_valid} correspondances MASt3R ↔ RTAB-Map trouvées")
    if n_valid < 3:
        sys.exit("Pas assez de correspondances (minimum 3)")

    src = np.array(centers_mast3r)   # (N, 3)
    dst = np.array(centers_rtabmap)  # (N, 3)

    # -- Alignement Sim3 (Umeyama)
    s, R_align, t_align = umeyama(src, dst)
    print(f"  Échelle Sim3 : {s:.6f}  (idéal ≈ 1.0)")

    # -- Évaluer les résidus
    src_aligned = s * (R_align @ src.T).T + t_align
    residuals = np.linalg.norm(src_aligned - dst, axis=1)
    print(f"  Résidu moyen  : {residuals.mean()*100:.2f} cm")
    print(f"  Résidu médian : {np.median(residuals)*100:.2f} cm")
    print(f"  Résidu max    : {residuals.max()*100:.2f} cm")

    # -- Appliquer la Sim3 à toutes les poses MASt3R → override_poses
    override = {}  # depth_path → {translation, quaternion}
    for i, img_name in enumerate(images_mast3r):
        if img_name not in name_to_mapping:
            continue
        entry = name_to_mapping[img_name]
        if entry.get("depth_path") is None:
            continue

        T_c2w = np.array(poses_flat[i], dtype=np.float64).reshape(4, 4)
        T_aligned = apply_sim3_to_c2w(T_c2w, s, R_align, t_align)

        translation = T_aligned[:3, 3].tolist()
        quaternion = rot_to_quat(T_aligned[:3, :3])

        override[entry["depth_path"]] = {
            "translation": translation,
            "quaternion": quaternion,
        }

    # -- Sauvegarder
    out_path = frames_dir / "override_poses.json"
    with open(out_path, "w") as f:
        json.dump(override, f, indent=2)
    print(f"  Override poses sauvegardées → {out_path}")
    print(f"    {len(override)} entrées (keyed by depth_path)")

    report = {
        "n_correspondences": n_valid,
        "sim3_scale": s,
        "residual_mean_m": float(residuals.mean()),
        "residual_median_m": float(np.median(residuals)),
        "residual_max_m": float(residuals.max()),
        "R_align": R_align.tolist(),
        "t_align": t_align.tolist(),
    }
    report_path = frames_dir / "alignment_report.json"
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"  Rapport alignment → {report_path.name}")

    print(f"\n  Prochaine étape :")
    scan_dir = frames_dir.parent
    print(f"    python tools/refusion_hires.py {scan_dir}/scan_log.json \\")
    print(f"      --override-poses {out_path} \\")
    print(f"      --voxel 0.01 --depth-max 3.0 --mask-rows 50 128 --mask-rows-2 0 15 --no-mesh --no-view")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames_dir",
                        help="Dossier contenant mast3r_poses.json + frame_mapping.json")
    args = parser.parse_args()

    frames_dir = Path(args.frames_dir).resolve()
    print(f"\n=== P01 — Alignement Sim3 MASt3R → RTAB-Map ===")
    print(f"  Dossier : {frames_dir}")
    align(frames_dir)


if __name__ == "__main__":
    main()
