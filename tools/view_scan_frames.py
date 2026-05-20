#!/usr/bin/env python3
"""
view_scan_frames.py — Viewer frame-par-frame d'un scan_log.json.

Affiche pour chaque frame :
  - Image RGB
  - Carte de profondeur (colormap)
  - Nuage de points projeté sur l'image (depth coloré par distance)

Navigation :
  [→] / [d] / [Entrée]  frame suivante
  [←] / [a]             frame précédente
  [q] / [Echap]         quitter

Usage:
    python3 tools/view_scan_frames.py \\
        Results_frames_magician/20/05_18h33/scan_log.json

Options:
    --start N     Commence à la frame N (défaut: 0)
    --max-frames N  Limite aux N premières frames du log
"""

import sys
import json
import argparse
from pathlib import Path

import numpy as np
import cv2
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

DEPTH_SCALE = 1000.0
FX, FY, CX, CY = 521.82, 521.83, 331.75, 236.73


def depth_to_pointcloud(depth_m: np.ndarray, max_dist: float = 6.0) -> np.ndarray:
    """Retourne (N,3) XYZ en repère caméra depuis une carte de profondeur."""
    H, W = depth_m.shape
    u = np.arange(W, dtype=np.float32)
    v = np.arange(H, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)
    valid = (depth_m > 0) & (depth_m < max_dist)
    z = depth_m[valid]
    x = (uu[valid] - CX) * z / FX
    y = (vv[valid] - CY) * z / FY
    return np.stack([x, y, z], axis=1)


def project_pointcloud(xyz: np.ndarray, img_shape: tuple) -> tuple:
    """Projette XYZ caméra → pixels (u, v) + distance z."""
    z = xyz[:, 2]
    u = (xyz[:, 0] * FX / z + CX).astype(int)
    v = (xyz[:, 1] * FY / z + CY).astype(int)
    H, W = img_shape[:2]
    mask = (u >= 0) & (u < W) & (v >= 0) & (v < H) & (z > 0)
    return u[mask], v[mask], z[mask]


class FrameViewer:
    def __init__(self, log: list, root: Path):
        self.log = log
        self.root = root
        self.idx = 0
        self.n = len(log)

        self.fig = plt.figure(figsize=(18, 7))
        self.fig.canvas.mpl_connect("key_press_event", self._on_key)
        gs = gridspec.GridSpec(1, 3, figure=self.fig, wspace=0.05)
        self.ax_rgb   = self.fig.add_subplot(gs[0, 0])
        self.ax_depth = self.fig.add_subplot(gs[0, 1])
        self.ax_proj  = self.fig.add_subplot(gs[0, 2])
        for ax in (self.ax_rgb, self.ax_depth, self.ax_proj):
            ax.axis("off")
        self._draw()

    def _load(self, entry: dict):
        depth_path = self.root / entry["depth_path"]
        rgb_path   = self.root / entry["rgb_path"]

        depth_raw = cv2.imread(str(depth_path), cv2.IMREAD_UNCHANGED)
        depth_m   = depth_raw.astype(np.float32) / DEPTH_SCALE if depth_raw is not None else None

        bgr = cv2.imread(str(rgb_path))
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB) if bgr is not None else None

        return rgb, depth_m

    def _draw(self):
        entry = self.log[self.idx]
        rgb, depth_m = self._load(entry)

        tilt = entry.get("commanded_tilt_rad") or 0.0
        ts   = entry.get("timestamp", "")
        title = (f"Frame {self.idx + 1}/{self.n}   "
                 f"{Path(entry.get('depth_path','')).name}   "
                 f"tilt={np.degrees(tilt):.1f}°   {ts}")
        self.fig.suptitle(title, fontsize=10)

        # RGB
        self.ax_rgb.cla(); self.ax_rgb.axis("off")
        if rgb is not None:
            self.ax_rgb.imshow(rgb)
        self.ax_rgb.set_title("RGB", fontsize=9)

        # Depth colormap
        self.ax_depth.cla(); self.ax_depth.axis("off")
        if depth_m is not None:
            valid = depth_m > 0
            d_vis = depth_m.copy()
            d_vis[~valid] = np.nan
            vmax = float(np.nanpercentile(d_vis, 95)) if valid.any() else 5.0
            im = self.ax_depth.imshow(d_vis, cmap="turbo", vmin=0.3, vmax=min(vmax, 6.0))
            n_valid = int(valid.sum())
            pct = 100.0 * n_valid / depth_m.size
            self.ax_depth.set_title(f"Profondeur  ({pct:.0f}% valides)", fontsize=9)
        else:
            self.ax_depth.set_title("Profondeur (manquant)", fontsize=9)

        # Nuage projeté sur RGB
        self.ax_proj.cla(); self.ax_proj.axis("off")
        if rgb is not None and depth_m is not None:
            self.ax_proj.imshow(rgb, alpha=0.6)
            xyz = depth_to_pointcloud(depth_m, max_dist=6.0)
            if len(xyz) > 0:
                u, v, z = project_pointcloud(xyz, rgb.shape)
                # sous-échantillonnage pour la visu
                step = max(1, len(u) // 8000)
                sc = self.ax_proj.scatter(
                    u[::step], v[::step], c=z[::step],
                    cmap="turbo", vmin=0.3, vmax=min(float(z.max()), 6.0),
                    s=1, linewidths=0, alpha=0.7
                )
            self.ax_proj.set_title("Nuage projeté", fontsize=9)
            self.ax_proj.set_xlim(0, rgb.shape[1])
            self.ax_proj.set_ylim(rgb.shape[0], 0)
        else:
            self.ax_proj.set_title("Nuage projeté (données manquantes)", fontsize=9)

        self.fig.canvas.draw_idle()

    def _on_key(self, event):
        if event.key in ("right", "d", "enter"):
            if self.idx < self.n - 1:
                self.idx += 1
                self._draw()
        elif event.key in ("left", "a"):
            if self.idx > 0:
                self.idx -= 1
                self._draw()
        elif event.key in ("q", "escape"):
            plt.close(self.fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("log", help="Chemin vers scan_log.json")
    parser.add_argument("--start",      type=int, default=0,    help="Index de départ (défaut: 0)")
    parser.add_argument("--max-frames", type=int, default=None, help="Limite aux N premières frames")
    args = parser.parse_args()

    log_path = Path(args.log).resolve()
    if not log_path.exists():
        sys.exit(f"Fichier introuvable : {log_path}")

    with open(log_path) as f:
        log = json.load(f)

    if args.max_frames is not None:
        log = log[:args.max_frames + 1]

    viewer = FrameViewer(log, root=_PROJECT_ROOT)
    viewer.idx = max(0, min(args.start, len(log) - 1))
    viewer._draw()
    plt.show()


if __name__ == "__main__":
    main()
