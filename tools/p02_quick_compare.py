#!/usr/bin/env python3
"""
p02_quick_compare.py — Comparaison rapide MapAnything vs Astra S sur 1 frame.  NÉCESSITE GPU.

Génère 2 PLY supplémentaires pour comparer avec tools/compare_pointclouds.py :
  - <base>_ma_rgbonly.ply        : MapAnything RGB-only (sans depth Astra)
  - <base>_ma_depthcompl.ply     : MapAnything RGB + depth Astra (depth completion)

Les PLY sont en coordonnées caméra (identique à compare_pointclouds.py).

Prérequis (machine Linux GPU) :
    git clone https://github.com/facebookresearch/map-anything.git
    cd map-anything && pip install -e .
    # Le modèle est téléchargé automatiquement depuis HuggingFace au premier lancement.

Usage :
    python tools/p02_quick_compare.py captured_data/snapshot_20260520_193047_rgb.jpg
    python tools/p02_quick_compare.py captured_data/snapshot_20260520_193047_rgb.jpg \\
        --out_dir ~/Desktop/ply_compare/
    python tools/p02_quick_compare.py path/to/rgb.jpg --no_depth_input  # RGB-only seulement
"""

import argparse
import struct
import sys
from pathlib import Path

import cv2
import numpy as np

# ── Intrinsèques Orbbec Astra S ───────────────────────────────────────────────
FX, FY = 521.82, 521.83
CX, CY = 331.75, 236.73
DEPTH_SCALE = 1000.0   # mm → m

# ── Masque IR ─────────────────────────────────────────────────────────────────
IR_ROWS = (0, 128)

# ── Filtre depth 3m (identique à MAGICIAN) ───────────────────────────────────
DEPTH_MAX_M = 3.0


def _intrinsics_matrix() -> np.ndarray:
    return np.array([[FX, 0, CX],
                     [0, FY, CY],
                     [0,  0,  1]], dtype=np.float32)


def _load_pair(rgb_path: Path):
    depth_path = Path(str(rgb_path).replace("_rgb.jpg", "_depth.png")
                                   .replace("_rgb.png", "_depth.png"))
    if not depth_path.exists():
        sys.exit(f"Depth introuvable : {depth_path}")
    bgr   = cv2.imread(str(rgb_path))
    depth = cv2.imread(str(depth_path), cv2.IMREAD_UNCHANGED)
    if bgr is None:
        sys.exit(f"Impossible de lire le RGB : {rgb_path}")
    if depth is None or depth.dtype != np.uint16:
        sys.exit(f"Depth invalide : {depth_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return rgb, depth


def _save_ply(path: Path, pts: np.ndarray, colors: np.ndarray):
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


def _pts3d_to_ply(path: Path, pts3d_cam: np.ndarray, rgb: np.ndarray,
                  conf: np.ndarray, conf_threshold: float = 1.5, depth_max: float = DEPTH_MAX_M):
    """
    pts3d_cam : (H, W, 3) coordonnées caméra (Z = profondeur)
    conf      : (H, W)    score confiance MapAnything
    """
    H, W = pts3d_cam.shape[:2]
    pts_flat    = pts3d_cam.reshape(-1, 3)
    colors_flat = rgb.reshape(-1, 3)
    conf_flat   = conf.reshape(-1)

    mask = (
        (conf_flat >= conf_threshold) &
        (pts_flat[:, 2] > 0) &
        (pts_flat[:, 2] <= depth_max)
    )
    _save_ply(path, pts_flat[mask].astype(np.float32), colors_flat[mask])


def run_mapanything(rgb: np.ndarray, depth_u16: np.ndarray | None, out_dir: Path, base: str,
                    conf_threshold: float = 1.5):
    """Lance l'inférence MapAnything et génère les PLY."""
    try:
        import torch
        from mapanything.models import MapAnything
        from mapanything.utils.image import preprocess_inputs
    except ImportError:
        sys.exit(
            "MapAnything non installé.\n"
            "  git clone https://github.com/facebookresearch/map-anything.git\n"
            "  cd map-anything && pip install -e ."
        )

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        print("  [!] Pas de GPU CUDA — inférence très lente sur CPU")

    print("  Chargement modèle MapAnything (HuggingFace, premier lancement = téléchargement)…")
    model = MapAnything.from_pretrained("facebook/map-anything").to(device)
    model.eval()

    H, W = rgb.shape[:2]
    img_tensor = torch.from_numpy(rgb).float()                  # (H, W, 3) [0, 255]
    K = _intrinsics_matrix()
    intr_tensor = torch.from_numpy(K)                           # (3, 3)

    # Depth Astra → float32 mètres, masque IR appliqué
    depth_m = None
    if depth_u16 is not None:
        depth_m_np = depth_u16.astype(np.float32) / DEPTH_SCALE
        depth_m_np[IR_ROWS[0]:IR_ROWS[1], :] = 0.0             # masque IR 0–127
        depth_m_np[depth_m_np > DEPTH_MAX_M] = 0.0             # au-delà de 3m → invalide
        depth_m = torch.from_numpy(depth_m_np)                  # (H, W)

    # ── Run 1 : RGB-only ──────────────────────────────────────────────────────
    print("\n  [Run 1] MapAnything RGB-only…")
    views_rgb = [{"img": img_tensor, "intrinsics": intr_tensor}]
    preds_rgb = model.infer(
        preprocess_inputs(views_rgb),
        memory_efficient_inference=True,
        use_amp=(device == "cuda"),
        amp_dtype="bf16",
        apply_mask=True,
        mask_edges=True,
        ignore_depth_inputs=True,
    )
    pred = preds_rgb[0]
    pts3d_cam = pred["pts3d_cam"].squeeze(0).detach().cpu().numpy()   # (H_out, W_out, 3)
    conf      = pred["conf"].squeeze(0).detach().cpu().numpy()         # (H_out, W_out)
    H_out, W_out = pts3d_cam.shape[:2]
    rgb_out = cv2.resize(rgb, (W_out, H_out), interpolation=cv2.INTER_LINEAR)
    pts_flat_dbg = pts3d_cam.reshape(-1, 3)
    conf_flat_dbg = conf.reshape(-1)
    out_rgb = out_dir / f"{base}_ma_rgbonly.ply"
    # RGB-only sans pose : depth non métrique → pas de filtre 3m + seuil conf adaptatif
    conf_p10 = float(np.percentile(conf, 10))
    conf_thr_rgb = min(conf_threshold, conf_p10)
    print(f"  [RGB-only] conf_threshold adaptatif : {conf_thr_rgb:.3f}  (p10={conf_p10:.3f}, max={conf.max():.3f})")
    _pts3d_to_ply(out_rgb, pts3d_cam, rgb_out, conf, conf_threshold=conf_thr_rgb, depth_max=float("inf"))

    # ── Run 2 : RGB + depth Astra (depth completion) ─────────────────────────
    if depth_m is not None:
        print("\n  [Run 2] MapAnything RGB + depth Astra (depth completion)…")
        views_dc = [{
            "img":              img_tensor,
            "intrinsics":       intr_tensor,
            "depth_z":          depth_m,
            "is_metric_scale":  torch.tensor([True]),
        }]
        preds_dc = model.infer(
            preprocess_inputs(views_dc),
            memory_efficient_inference=True,
            use_amp=(device == "cuda"),
            amp_dtype="bf16",
            apply_mask=True,
            mask_edges=True,
            ignore_depth_inputs=False,
        )
        pred2 = preds_dc[0]
        pts3d_cam2 = pred2["pts3d_cam"].squeeze(0).detach().cpu().numpy()
        conf2      = pred2["conf"].squeeze(0).detach().cpu().numpy()
        H_out2, W_out2 = pts3d_cam2.shape[:2]
        rgb_out2 = cv2.resize(rgb, (W_out2, H_out2), interpolation=cv2.INTER_LINEAR)
        out_dc = out_dir / f"{base}_ma_depthcompl.ply"
        _pts3d_to_ply(out_dc, pts3d_cam2, rgb_out2, conf2)
    else:
        print("  [Run 2] skippé (--no_depth_input)")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("rgb_path", help="Chemin vers le fichier RGB (_rgb.jpg)")
    parser.add_argument("--out_dir", default=None,
                        help="Dossier de sortie (défaut : même dossier que rgb_path)")
    parser.add_argument("--no_depth_input", action="store_true",
                        help="Ne pas passer la depth Astra à MapAnything (RGB-only seulement)")
    parser.add_argument("--conf_threshold", type=float, default=1.5,
                        help="Seuil de confiance MapAnything pour garder un point (défaut: 1.5)")
    args = parser.parse_args()

    rgb_path = Path(args.rgb_path).resolve()
    out_dir  = Path(args.out_dir).resolve() if args.out_dir else rgb_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    base = rgb_path.stem.replace("_rgb", "")

    print(f"\n=== P02 — Comparaison MapAnything vs Astra S ===")
    print(f"  Image : {rgb_path}")

    rgb, depth = _load_pair(rgb_path)
    H, W = rgb.shape[:2]
    valid = int((depth > 0).sum())
    print(f"  Résolution : {W}×{H}  |  pixels Astra valides : {valid:,}/{H*W:,}")

    depth_input = None if args.no_depth_input else depth
    run_mapanything(rgb, depth_input, out_dir, base, conf_threshold=args.conf_threshold)

    print("\n  Done. PLY générés dans", out_dir)
    print("  Comparer dans MeshLab / CloudCompare :")
    print(f"    {base}_ma_rgbonly.ply      ← MapAnything RGB-only")
    print(f"    {base}_ma_depthcompl.ply   ← MapAnything depth completion (RGB + Astra)")
    print(f"    {base}_raw.ply             ← Astra brut (depuis compare_pointclouds.py)")
    print(f"    {base}_filt_3m_ir.ply      ← Astra filtré 3m + IR 0:128")


if __name__ == "__main__":
    main()
