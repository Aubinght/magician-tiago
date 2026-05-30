#!/usr/bin/env python3
"""
p02_mapanything_depth.py — Depth maps métriques RGB-only via map-anything.

Passe chaque frame RGB + intrinsèques Astra + pose RTAB-Map (cam2world) à
map-anything. Prédit une depth map métrique sans artefact IR barre, ancrée
sur les poses RTAB-Map (qui ont déjà le loop closure).

Résultat : combine la qualité géométrique RGB-only (zéro artefact IR) avec
le loop closure RTAB-Map. Meilleur des deux mondes.

Usage (conda activate mapanything) :
    python tools/p02_mapanything_depth.py \\
        Results_frames_magician/20/05_18h33/scan_log.json

    # Puis refusion avec ces depths + poses RTAB-Map (pas de --mask-rows) :
    conda activate cloudspace
    python tools/refusion_hires.py \\
        Results_frames_magician/20/05_18h33/scan_log.json \\
        --mast3r-depth-dir Results_frames_magician/20/05_18h33/mapanything_depths/ \\
        --voxel 0.01 --depth-max 3.0 --no-mesh --no-view

Sortie :
    <scan_dir>/mapanything_depths/frame_XXXX_depth.png
    uint16 PNG, mm, 640×480 — même format que depth Astra.
    Nommé d'après depth_path de chaque entrée scan_log.json.

Convention poses RTAB-Map → map-anything :
    scan_log.json stocke T_map_cam : translation + quaternion (qx,qy,qz,qw)
    = pose de la caméra optique dans le repère map (cam2world).
    Le frame optique Astra suit la convention OpenCV (+X droit, +Y bas, +Z avant).
    map-anything attend cam2world OpenCV → compatibilité directe, pas de conversion.
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Optional

import numpy as np
import cv2

# Intrinsèques Astra S (section 6 NOTES.md)
ASTRA = {"width": 640, "height": 480, "fx": 521.82, "fy": 521.83, "cx": 331.75, "cy": 236.73}
K_ASTRA = np.array([
    [ASTRA["fx"], 0.0, ASTRA["cx"]],
    [0.0, ASTRA["fy"], ASTRA["cy"]],
    [0.0, 0.0, 1.0],
], dtype=np.float32)


def quat_to_rot(q_xyzw):
    x, y, z, w = q_xyzw
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-w*z),   2*(x*z+w*y)  ],
        [2*(x*y+w*z),   1-2*(x*x+z*z), 2*(y*z-w*x)  ],
        [2*(x*z-w*y),   2*(y*z+w*x),   1-2*(x*x+y*y)],
    ], dtype=np.float64)


def build_cam2world(translation, quaternion):
    """Build 4×4 cam2world from scan_log translation + quaternion (xyzw)."""
    T = np.eye(4, dtype=np.float64)
    T[:3, :3] = quat_to_rot(quaternion)
    T[:3, 3] = translation
    return T


def run_mapanything(scan_log_path: Path, out_dir: Path,
                    batch_size: int, max_frames: Optional[int],
                    confidence_percentile: int) -> None:
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

    import torch
    try:
        from mapanything.models import MapAnything
        from mapanything.utils.image import preprocess_inputs
    except ImportError as e:
        sys.exit(
            f"Import mapanything échoué : {e}\n"
            "Activer l'env : conda activate mapanything\n"
            "Install : cd map-anything && pip install -e ."
        )

    with open(scan_log_path) as f:
        log = json.load(f)

    if max_frames is not None:
        log = log[:max_frames]

    out_dir.mkdir(parents=True, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"  Device : {device}  ({len(log)} frames)")

    print("  Chargement modèle map-anything (facebook/map-anything)…")
    model = MapAnything.from_pretrained("facebook/map-anything").to(device)
    model.eval()
    torch.cuda.empty_cache()
    vram_used = torch.cuda.memory_allocated() / 1e9
    print(f"  Modèle chargé. VRAM modèle : {vram_used:.1f} GB")

    n_saved = 0
    # Force batch_size=1 : le cross-view attention entre plusieurs views
    # consomme trop de VRAM sur RTX 2070 8GB. 1 frame = monoculaire = minimum VRAM.
    effective_batch = 1
    n_batches = len(log)

    for b in range(n_batches):
        batch_entries = [log[b]]
        print(f"  Frame {b+1}/{n_batches}…", end=" ")

        views = []
        valid_indices = []  # indices dans batch_entries qui ont des images valides

        for j, entry in enumerate(batch_entries):
            rgb_path = Path(entry["rgb_path"])
            if not rgb_path.is_absolute():
                rgb_path = scan_log_path.parent / rgb_path
            if not rgb_path.exists():
                rgb_path = Path(__file__).parent.parent / entry["rgb_path"]
            if not rgb_path.exists():
                print(f"  [!] RGB introuvable : {entry['rgb_path']}")
                continue

            bgr = cv2.imread(str(rgb_path))
            if bgr is None:
                print(f"  [!] Impossible de lire : {rgb_path}")
                continue
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)  # (H, W, 3) uint8

            t = entry["translation"]
            q = entry["quaternion"]  # [qx, qy, qz, qw]
            T_cam2world = build_cam2world(t, q).astype(np.float32)

            view = {
                "img": rgb,                                                        # (H, W, 3) uint8
                "intrinsics": torch.tensor(K_ASTRA, dtype=torch.float32),         # (3, 3)
                "camera_poses": torch.tensor(T_cam2world, dtype=torch.float32),   # (4, 4)
                "is_metric_scale": torch.tensor([True]),
            }
            views.append(view)
            valid_indices.append(j)

        if not views:
            print(f"skip (image introuvable)")
            continue

        # Prétraitement (resize + normalisation)
        processed = preprocess_inputs(views)

        with torch.no_grad():
            predictions = model.infer(
                processed,
                memory_efficient_inference=True,
                minibatch_size=1,      # 1 view à la fois en interne
                use_amp=True,
                amp_dtype="bf16",      # autocast bf16 — activations légères, params float32
                apply_mask=True,
                mask_edges=True,
                apply_confidence_mask=(confidence_percentile > 0),
                confidence_percentile=confidence_percentile,
                ignore_pose_inputs=False,
                ignore_calibration_inputs=False,
            )

        # Extraire et sauvegarder les depth maps
        for k, (j, pred) in enumerate(zip(valid_indices, predictions)):
            entry = batch_entries[j]

            # depth_z shape : (1, H_model, W_model, 1) — squeeze pour avoir (H, W)
            if "depth_z" in pred and pred["depth_z"] is not None:
                depth_t = pred["depth_z"]
            elif "pts3d_cam" in pred and pred["pts3d_cam"] is not None:
                depth_t = pred["pts3d_cam"][..., 2:3]
            else:
                print(f"  [!] Pas de depth dans la prédiction frame {b*batch_size+j}")
                continue

            if hasattr(depth_t, "detach"):
                depth_np = depth_t.detach().cpu().float().numpy()
            else:
                depth_np = np.array(depth_t, dtype=np.float32)

            # Normaliser shape : retirer toutes les dims 1 pour obtenir (H, W)
            depth_np = depth_np.squeeze()

            # Redimensionner à la résolution Astra si nécessaire
            if depth_np.shape != (ASTRA["height"], ASTRA["width"]):
                depth_np = cv2.resize(depth_np, (ASTRA["width"], ASTRA["height"]),
                                      interpolation=cv2.INTER_LINEAR)

            # Convertir en uint16 mm
            depth_mm = (depth_np * 1000.0).clip(0, 65535).astype(np.uint16)

            # Nom de sortie basé sur depth_path (comme --mast3r-depth-dir l'attend)
            depth_stem = Path(entry["depth_path"]).stem  # ex: snapshot_20260520_183416_depth
            out_name = depth_stem + "_depth.png"
            out_path = out_dir / out_name
            cv2.imwrite(str(out_path), depth_mm)
            n_saved += 1

            med = int(np.median(depth_mm[depth_mm > 0])) if (depth_mm > 0).any() else 0
            print(f"median={med/1000:.2f}m  valid={((depth_mm>0).mean()*100):.0f}%")

        del predictions, processed, views
        torch.cuda.empty_cache()

    print(f"\n  {n_saved}/{len(log)} depth maps sauvegardées → {out_dir}/")
    print(f"\nEtape suivante (conda activate cloudspace) :")
    print(f"  python tools/refusion_hires.py {scan_log_path} \\")
    print(f"      --mast3r-depth-dir {out_dir}/ \\")
    print(f"      --voxel 0.01 --depth-max 3.0 --no-mesh --no-view")
    print(f"  # → scan_final_hires_v01cm_dmax30dm_mast3rdepth.ply")
    print(f"  # (pas de --mask-rows : pas d'artefact IR dans ces depths)")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scan_log", help="Chemin vers scan_log.json")
    parser.add_argument("--out-dir", default=None,
                        help="Dossier de sortie (défaut: <scan_dir>/mapanything_depths/)")
    parser.add_argument("--batch-size", type=int, default=8,
                        help="Frames par batch (défaut 8, réduire si OOM)")
    parser.add_argument("--max-frames", type=int, default=None,
                        help="Limiter aux N premières frames (test)")
    parser.add_argument("--confidence-percentile", type=int, default=10,
                        help="Masquer bottom X%% de confiance (0=désactivé, défaut 10)")
    args = parser.parse_args()

    scan_log_path = Path(args.scan_log).resolve()
    if not scan_log_path.exists():
        sys.exit(f"scan_log.json introuvable : {scan_log_path}")

    out_dir = Path(args.out_dir).resolve() if args.out_dir else scan_log_path.parent / "mapanything_depths"

    print(f"\n=== P02 — map-anything depth maps ===")
    print(f"  scan_log : {scan_log_path}")
    print(f"  out_dir  : {out_dir}")
    print(f"  batch    : {args.batch_size} frames")

    run_mapanything(scan_log_path, out_dir, args.batch_size, args.max_frames,
                    args.confidence_percentile)


if __name__ == "__main__":
    main()
