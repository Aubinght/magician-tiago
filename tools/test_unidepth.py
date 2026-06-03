"""
Test UniDepth v2 ViT-S sur une ou plusieurs frames RGB.

Génère un PLY dans --out_dir pour comparer avec les PLY Astra existants.

Usage (Mac CPU) :
    python3 tools/test_unidepth.py \
        captured_data/snapshot_20260520_193047_rgb.jpg \
        --out_dir ~/Desktop/ply_compare/

Usage (Linux GPU, env cloudspace) :
    conda activate cloudspace
    python tools/test_unidepth.py \
        captured_data/snapshot_20260520_193047_rgb.jpg \
        --out_dir ~/Desktop/ply_compare/

Installation UniDepth (une seule fois, par env) :
    pip install "git+https://github.com/lpiccinelli-eth/UniDepth.git" --no-deps
    pip install einops timm huggingface-hub wandb

Le modèle est téléchargé automatiquement depuis HuggingFace (~350 MB) et mis
en cache dans ~/.cache/huggingface/.
"""

import argparse
import os
import sys
import warnings

import cv2
import numpy as np
import torch

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# ── Intrinsèques Astra S calibrées ───────────────────────────────────────────
K_ASTRA = np.array([
    [521.82,   0.0,  331.75],
    [  0.0,  521.83, 236.73],
    [  0.0,    0.0,    1.0 ],
], dtype=np.float64)

DEPTH_SCALE   = 1000.0   # mm → m
DEPTH_MAX_M   = 6.0
CONF_PERCENTILE = 10     # garder les N% points les plus confiants


def load_unidepth(device: str):
    from unidepth.models import UniDepthV2
    print(f"[UniDepth] Chargement modèle ViT-S sur {device}…", flush=True)
    model = UniDepthV2.from_pretrained("lpiccinelli/unidepth-v2-vits14")
    model = model.to(device).eval()
    print("[UniDepth] Modèle prêt.", flush=True)
    return model


def infer_depth(model, rgb_path: str, device: str) -> tuple[np.ndarray, np.ndarray]:
    """
    Retourne (depth_m, conf) tous deux (H, W) float32.
    depth_m = 0 sur les pixels non fiables.
    """
    from unidepth.utils.camera import Pinhole

    bgr = cv2.imread(rgb_path)
    if bgr is None:
        raise FileNotFoundError(f"Impossible de lire : {rgb_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)  # (H, W, 3) uint8

    rgb_t  = torch.from_numpy(rgb).permute(2, 0, 1).unsqueeze(0).float().to(device)
    K_t    = torch.from_numpy(K_ASTRA).float().to(device)
    camera = Pinhole(K=K_t)

    with torch.no_grad():
        preds = model.infer(rgb_t, camera)

    depth_m = preds["depth"].squeeze().cpu().numpy().astype(np.float32)

    # confidence : certains checkpoints exposent "confidence", sinon on utilise
    # une heuristique : pixels depth cohérents avec la médiane locale
    if "confidence" in preds:
        conf = preds["confidence"].squeeze().cpu().numpy().astype(np.float32)
    else:
        # proxy : 1 / (|depth - median_local| + 1e-3)  — on le normalise [0,1]
        from scipy.ndimage import uniform_filter
        local_med = uniform_filter(depth_m, size=15)
        conf = 1.0 / (np.abs(depth_m - local_med) + 1e-3)
        conf = (conf - conf.min()) / (conf.max() - conf.min() + 1e-9)

    return depth_m, conf


def depth_to_ply(rgb_path: str, depth_m: np.ndarray, conf: np.ndarray,
                 conf_percentile: int, depth_max: float, out_path: str):
    """Projette la depth map en nuage de points coloré et sauvegarde en PLY."""
    bgr = cv2.imread(rgb_path)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    H, W = depth_m.shape
    fx, fy = K_ASTRA[0, 0], K_ASTRA[1, 1]
    cx, cy = K_ASTRA[0, 2], K_ASTRA[1, 2]

    # seuil confiance
    thr = np.percentile(conf, 100 - conf_percentile)
    mask = (conf >= thr) & (depth_m > 0.1) & (depth_m <= depth_max)

    us = np.arange(W)
    vs = np.arange(H)
    uu, vv = np.meshgrid(us, vs)

    x = (uu - cx) / fx * depth_m
    y = (vv - cy) / fy * depth_m
    z = depth_m

    pts   = np.stack([x[mask], y[mask], z[mask]], axis=1).astype(np.float32)
    colors = rgb.reshape(-1, 3)[mask.ravel()].astype(np.uint8)

    # écriture PLY ASCII
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w") as f:
        f.write("ply\nformat ascii 1.0\n")
        f.write(f"element vertex {len(pts)}\n")
        f.write("property float x\nproperty float y\nproperty float z\n")
        f.write("property uchar red\nproperty uchar green\nproperty uchar blue\n")
        f.write("end_header\n")
        for p, c in zip(pts, colors):
            f.write(f"{p[0]:.4f} {p[1]:.4f} {p[2]:.4f} {c[0]} {c[1]} {c[2]}\n")

    print(f"[UniDepth] PLY → {out_path}  ({len(pts)} pts)", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Test UniDepth v2 ViT-S → PLY")
    parser.add_argument("rgb_paths", nargs="+", help="Chemins vers les images RGB")
    parser.add_argument("--out_dir", default=os.path.expanduser("~/Desktop/ply_compare/"),
                        help="Dossier de sortie pour les PLY")
    parser.add_argument("--depth_max", type=float, default=DEPTH_MAX_M)
    parser.add_argument("--conf_percentile", type=int, default=CONF_PERCENTILE,
                        help="Garder les N%% pixels les plus confiants (défaut=10)")
    parser.add_argument("--cpu", action="store_true", help="Forcer CPU même si CUDA dispo")
    args = parser.parse_args()

    device = "cpu" if args.cpu or not torch.cuda.is_available() else "cuda"
    print(f"[UniDepth] Device : {device}", flush=True)

    model = load_unidepth(device)

    for rgb_path in args.rgb_paths:
        stem = os.path.splitext(os.path.basename(rgb_path))[0]
        out_path = os.path.join(args.out_dir, f"{stem}_unidepth.ply")

        print(f"\n[UniDepth] Inférence : {rgb_path}", flush=True)
        depth_m, conf = infer_depth(model, rgb_path, device)

        print(f"  depth median={np.median(depth_m[depth_m>0]):.3f}m  "
              f"max={depth_m.max():.3f}m  "
              f"pixels valides={np.mean(depth_m>0.1)*100:.1f}%", flush=True)

        depth_to_ply(rgb_path, depth_m, conf,
                     conf_percentile=args.conf_percentile,
                     depth_max=args.depth_max,
                     out_path=out_path)


if __name__ == "__main__":
    main()
