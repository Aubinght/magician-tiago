"""
Génère 3 PLY depuis une paire RGB+depth pour comparer les filtres MAGICIAN.

Usage:
    python tools/compare_pointclouds.py captured_data/snapshot_20260520_193047_rgb.jpg
"""

import argparse
import os
import struct
import sys

import cv2
import numpy as np

# ── Intrinsèques Orbbec Astra S ───────────────────────────────────────────────
FX, FY = 521.82, 521.83
CX, CY = 331.75, 236.73
DEPTH_SCALE = 1000.0   # mm → m
SCENE_SCALE = 10.0     # m → unités MAGICIAN

# ── Masque IR ────────────────────────────────────────────────────────────────
IR_ROWS = (0, 128)   # lignes y=0..127 (barre IR + bande top)

SENSOR_RANGE_M = 3.0        # filtre MAGICIAN (sensor_range=30 u. / scene_scale=10)
GATHERING_FACTOR = 0.10     # params.gathering_factor * 2


def load_pair(rgb_path: str):
    depth_path = rgb_path.replace("_rgb.jpg", "_depth.png").replace("_rgb.png", "_depth.png")
    if not os.path.isfile(depth_path):
        sys.exit(f"Depth map introuvable : {depth_path}")

    bgr   = cv2.imread(rgb_path)
    depth = cv2.imread(depth_path, cv2.IMREAD_UNCHANGED)
    if bgr is None:
        sys.exit(f"Impossible de lire le RGB : {rgb_path}")
    if depth is None or depth.dtype != np.uint16:
        sys.exit(f"Depth invalide (attendu uint16) : {depth_path}")

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return rgb, depth


def depth_to_points(rgb: np.ndarray, depth_u16: np.ndarray, mask_2d: np.ndarray):
    """
    Project masked pixels into world space (camera frame).
    Returns (N,3) XYZ float32 and (N,3) RGB uint8.
    """
    H, W = depth_u16.shape
    depth_m = depth_u16.astype(np.float32) / DEPTH_SCALE

    ys, xs = np.where(mask_2d)
    z = depth_m[ys, xs]
    x = (xs - CX) * z / FX
    y = (ys - CY) * z / FY

    pts    = np.stack([x, y, z], axis=1).astype(np.float32)
    colors = rgb[ys, xs]                 # (N, 3) uint8
    return pts, colors


def save_ply(path: str, pts: np.ndarray, colors: np.ndarray):
    n = len(pts)
    header = (
        "ply\nformat binary_little_endian 1.0\n"
        f"element vertex {n}\n"
        "property float x\nproperty float y\nproperty float z\n"
        "property uchar red\nproperty uchar green\nproperty uchar blue\n"
        "end_header\n"
    )
    with open(path, "wb") as f:
        f.write(header.encode("ascii"))
        for i in range(n):
            f.write(struct.pack("<fffBBB",
                pts[i, 0], pts[i, 1], pts[i, 2],
                int(colors[i, 0]), int(colors[i, 1]), int(colors[i, 2])))
    print(f"  → {path}  ({n:,} points)")


def build_mask_raw(depth_u16: np.ndarray) -> np.ndarray:
    """Filtre minimal : retirer les pixels sans retour (depth=0)."""
    return depth_u16 > 0


def build_mask_filtered(depth_u16: np.ndarray) -> np.ndarray:
    """Filtre 3m + masque IR (y=0–127)."""
    depth_m = depth_u16.astype(np.float32) / DEPTH_SCALE
    mask = (depth_u16 > 0) & (depth_m <= SENSOR_RANGE_M)
    mask[IR_ROWS[0]:IR_ROWS[1], :] = False
    return mask


def build_mask_magician(depth_u16: np.ndarray, seed: int = 42) -> np.ndarray:
    """Filtre 3m + bandes IR + gathering_factor 10% (échantillonnage aléatoire)."""
    mask = build_mask_filtered(depth_u16)
    ys, xs = np.where(mask)
    n_total = len(ys)
    n_keep  = int(n_total * GATHERING_FACTOR)
    rng = np.random.default_rng(seed)
    chosen = rng.choice(n_total, size=n_keep, replace=False)
    mask2 = np.zeros_like(mask)
    mask2[ys[chosen], xs[chosen]] = True
    return mask2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rgb_path", help="Chemin vers le fichier RGB (_rgb.jpg)")
    parser.add_argument("--out_dir", default=None, help="Dossier de sortie (défaut : même dossier que rgb_path)")
    args = parser.parse_args()

    rgb_path = args.rgb_path
    out_dir  = args.out_dir or os.path.dirname(os.path.abspath(rgb_path))
    base     = os.path.splitext(os.path.basename(rgb_path))[0].replace("_rgb", "")

    print(f"Chargement de {rgb_path} …")
    rgb, depth = load_pair(rgb_path)
    H, W = depth.shape
    print(f"  Résolution depth : {W}×{H}  |  dtype : {depth.dtype}")
    print(f"  Pixels valides (depth>0) : {(depth>0).sum():,} / {H*W:,}")

    cases = [
        ("raw",        build_mask_raw(depth),      "Sans filtre (depth>0)"),
        ("filt_3m_ir", build_mask_filtered(depth), "3m + masque IR"),
        ("magician",   build_mask_magician(depth), f"MAGICIAN (3m + IR + {GATHERING_FACTOR*100:.0f}%)"),
    ]

    print()
    for suffix, mask, label in cases:
        print(f"[{label}]")
        pts, colors = depth_to_points(rgb, depth, mask)
        out_path = os.path.join(out_dir, f"{base}_{suffix}.ply")
        save_ply(out_path, pts, colors)

    print("\nDone. Ouvrir les PLY dans MeshLab ou CloudCompare pour comparer.")


if __name__ == "__main__":
    main()
