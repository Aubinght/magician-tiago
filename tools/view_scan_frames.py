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

Annotations :
  [f]                   flaguer / dé-flaguer la frame comme problématique
  clic + drag           dessiner un rectangle sur la zone problématique (mode défaut)
  [m]                   basculer entre mode rectangle et cercle
  [c]                   effacer toutes les annotations de la frame courante
  [w]                   sauvegarder les annotations dans view_annotations.json

Usage:
    python3 tools/view_scan_frames.py \\
        Results_frames_magician/20/05_18h33/scan_log.json

Options:
    --start N       Commence à la frame N (défaut: 0)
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
import matplotlib.patches as mpatches

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

DEPTH_SCALE = 1000.0
FX, FY, CX, CY = 521.82, 521.83, 331.75, 236.73


def depth_to_pointcloud(depth_m: np.ndarray, max_dist: float = 6.0) -> np.ndarray:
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
    z = xyz[:, 2]
    u = (xyz[:, 0] * FX / z + CX).astype(int)
    v = (xyz[:, 1] * FY / z + CY).astype(int)
    H, W = img_shape[:2]
    mask = (u >= 0) & (u < W) & (v >= 0) & (v < H) & (z > 0)
    return u[mask], v[mask], z[mask]


class FrameViewer:
    def __init__(self, log: list, root: Path, annotations_path: Path):
        self.log = log
        self.root = root
        self.annotations_path = annotations_path
        self.idx = 0
        self.n = len(log)

        # annotations: {frame_idx: {"flagged": bool, "circles": [[cx, cy, r], ...]}}
        self.annotations: dict = {}
        if annotations_path.exists():
            with open(annotations_path) as f:
                raw = json.load(f)
            self.annotations = {int(k): v for k, v in raw.items()}
            n_flags = sum(1 for v in self.annotations.values() if v.get("flagged"))
            print(f"Annotations chargées : {len(self.annotations)} frames, {n_flags} flagées")

        self._mode = "rect"     # "rect" ou "circle"
        self._press_xy = None   # (x, y) image-coords au moment du clic
        self._temp_patches = [] # patches temporaires pendant le drag

        self.fig = plt.figure(figsize=(18, 7))
        self.fig.canvas.mpl_connect("key_press_event",    self._on_key)
        self.fig.canvas.mpl_connect("button_press_event", self._on_press)
        self.fig.canvas.mpl_connect("button_release_event", self._on_release)
        self.fig.canvas.mpl_connect("motion_notify_event",  self._on_motion)

        gs = gridspec.GridSpec(1, 3, figure=self.fig, wspace=0.05)
        self.ax_rgb   = self.fig.add_subplot(gs[0, 0])
        self.ax_depth = self.fig.add_subplot(gs[0, 1])
        self.ax_proj  = self.fig.add_subplot(gs[0, 2])
        for ax in (self.ax_rgb, self.ax_depth, self.ax_proj):
            ax.axis("off")
        self._draw()

    # ------------------------------------------------------------------
    # Chargement
    # ------------------------------------------------------------------
    def _load(self, entry: dict):
        depth_path = self.root / entry["depth_path"]
        rgb_path   = self.root / entry["rgb_path"]
        depth_raw = cv2.imread(str(depth_path), cv2.IMREAD_UNCHANGED)
        depth_m   = depth_raw.astype(np.float32) / DEPTH_SCALE if depth_raw is not None else None
        bgr = cv2.imread(str(rgb_path))
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB) if bgr is not None else None
        return rgb, depth_m

    # ------------------------------------------------------------------
    # Rendu
    # ------------------------------------------------------------------
    def _ann(self) -> dict:
        return self.annotations.get(self.idx, {"flagged": False, "circles": []})

    def _draw(self):
        entry  = self.log[self.idx]
        rgb, depth_m = self._load(entry)
        ann    = self._ann()
        flagged = ann.get("flagged", False)

        tilt  = entry.get("commanded_tilt_rad") or 0.0
        flag_str = "  🚩 FLAGUÉ" if flagged else ""
        mode_str = f"  [{self._mode.upper()}]"
        title = (f"Frame {self.idx + 1}/{self.n}   "
                 f"{Path(entry.get('depth_path','')).name}   "
                 f"tilt={np.degrees(tilt):.1f}°{flag_str}{mode_str}")
        self.fig.suptitle(title, fontsize=10,
                          color="red" if flagged else "black",
                          fontweight="bold" if flagged else "normal")

        # Fond rouge si flagué
        bg = "#fff0f0" if flagged else "white"
        self.fig.patch.set_facecolor(bg)

        # RGB
        self.ax_rgb.cla(); self.ax_rgb.axis("off")
        if rgb is not None:
            self.ax_rgb.imshow(rgb)
        self.ax_rgb.set_title("RGB", fontsize=9)

        # Depth colormap
        self.ax_depth.cla(); self.ax_depth.axis("off")
        if depth_m is not None:
            valid = depth_m > 0
            d_vis = depth_m.copy(); d_vis[~valid] = np.nan
            vmax  = float(np.nanpercentile(d_vis, 95)) if valid.any() else 5.0
            self.ax_depth.imshow(d_vis, cmap="turbo", vmin=0.3, vmax=min(vmax, 6.0))
            pct = 100.0 * int(valid.sum()) / depth_m.size
            self.ax_depth.set_title(f"Profondeur  ({pct:.0f}% valides)", fontsize=9)
        else:
            self.ax_depth.set_title("Profondeur (manquant)", fontsize=9)

        # Nuage projeté
        self.ax_proj.cla(); self.ax_proj.axis("off")
        if rgb is not None and depth_m is not None:
            self.ax_proj.imshow(rgb, alpha=0.6)
            xyz = depth_to_pointcloud(depth_m, max_dist=6.0)
            if len(xyz) > 0:
                u, v, z = project_pointcloud(xyz, rgb.shape)
                step = max(1, len(u) // 8000)
                self.ax_proj.scatter(
                    u[::step], v[::step], c=z[::step],
                    cmap="turbo", vmin=0.3, vmax=min(float(z.max()), 6.0),
                    s=1, linewidths=0, alpha=0.7)
            self.ax_proj.set_title("Nuage projeté", fontsize=9)
            self.ax_proj.set_xlim(0, rgb.shape[1])
            self.ax_proj.set_ylim(rgb.shape[0], 0)
        else:
            self.ax_proj.set_title("Nuage projeté (données manquantes)", fontsize=9)

        # Dessiner les annotations sauvegardées
        self._draw_circles(ann.get("circles", []))
        self._draw_rects(ann.get("rects", []))

        self.fig.canvas.draw_idle()

    def _draw_circles(self, circles: list):
        for (cx, cy, r) in circles:
            for ax in (self.ax_rgb, self.ax_depth, self.ax_proj):
                ax.add_patch(mpatches.Circle(
                    (cx, cy), r,
                    fill=False, edgecolor="red", linewidth=2.0, linestyle="--"))
                ax.plot(cx, cy, "r+", markersize=8, linewidth=1.5)

    def _draw_rects(self, rects: list):
        for (x0, y0, x1, y1) in rects:
            w, h = x1 - x0, y1 - y0
            for ax in (self.ax_rgb, self.ax_depth, self.ax_proj):
                ax.add_patch(mpatches.Rectangle(
                    (x0, y0), w, h,
                    fill=False, edgecolor="red", linewidth=2.0, linestyle="--"))

    # ------------------------------------------------------------------
    # Annotations — flag / cercles
    # ------------------------------------------------------------------
    def _ensure_ann(self):
        if self.idx not in self.annotations:
            self.annotations[self.idx] = {"flagged": False, "circles": []}

    def _toggle_flag(self):
        self._ensure_ann()
        self.annotations[self.idx]["flagged"] = not self.annotations[self.idx]["flagged"]
        state = "FLAGUÉ" if self.annotations[self.idx]["flagged"] else "dé-flagué"
        print(f"Frame {self.idx} {state}")
        self._draw()

    def _clear_circles(self):
        self._ensure_ann()
        self.annotations[self.idx]["circles"] = []
        self.annotations[self.idx]["rects"] = []
        print(f"Frame {self.idx} : annotations effacées")
        self._draw()

    def _toggle_mode(self):
        self._mode = "circle" if self._mode == "rect" else "rect"
        print(f"Mode : {self._mode}")
        self._draw()

    def _save(self):
        out = {str(k): v for k, v in self.annotations.items()}
        with open(self.annotations_path, "w") as f:
            json.dump(out, f, indent=2)
        n_flags = sum(1 for v in self.annotations.values() if v.get("flagged"))
        n_circles = sum(len(v.get("circles", [])) for v in self.annotations.values())
        print(f"Sauvegardé → {self.annotations_path}  ({n_flags} frames flagées, {n_circles} cercles)")

    # ------------------------------------------------------------------
    # Gestion souris — clic+drag = cercle (centre=clic, rayon=distance)
    # ------------------------------------------------------------------
    def _ax_contains(self, event):
        for ax in (self.ax_rgb, self.ax_depth, self.ax_proj):
            if ax.contains(event)[0] or event.inaxes is ax:
                return ax
        return None

    def _event_to_img_coords(self, event, ax):
        """Convertit les coordonnées de l'event en coordonnées image (pixels)."""
        if event.xdata is None or event.ydata is None:
            return None, None
        return event.xdata, event.ydata

    def _on_press(self, event):
        if event.button != 1:
            return
        ax = self._ax_contains(event)
        if ax is None or event.xdata is None:
            return
        self._press_xy = (event.xdata, event.ydata)

    def _clear_temp(self):
        for p in self._temp_patches:
            try:
                p.remove()
            except Exception:
                pass
        self._temp_patches = []

    def _on_motion(self, event):
        if self._press_xy is None or event.xdata is None:
            return
        x0, y0 = self._press_xy
        x1, y1 = event.xdata, event.ydata
        self._clear_temp()
        for ax in (self.ax_rgb, self.ax_depth, self.ax_proj):
            if self._mode == "rect":
                p = mpatches.Rectangle(
                    (min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0),
                    fill=False, edgecolor="orange", linewidth=1.5, linestyle="--")
            else:
                r = np.hypot(x1 - x0, y1 - y0)
                p = mpatches.Circle(
                    (x0, y0), r,
                    fill=False, edgecolor="orange", linewidth=1.5, linestyle="--")
            ax.add_patch(p)
            self._temp_patches.append(p)
        self.fig.canvas.draw_idle()

    def _on_release(self, event):
        if self._press_xy is None or event.button != 1:
            return
        if event.xdata is None:
            self._press_xy = None
            return
        x0, y0 = self._press_xy
        x1, y1 = event.xdata, event.ydata
        self._press_xy = None
        self._clear_temp()
        self._ensure_ann()
        if self._mode == "rect":
            if abs(x1 - x0) < 5 and abs(y1 - y0) < 5:
                self.fig.canvas.draw_idle()
                return
            rx0, ry0 = min(x0, x1), min(y0, y1)
            rx1, ry1 = max(x0, x1), max(y0, y1)
            if "rects" not in self.annotations[self.idx]:
                self.annotations[self.idx]["rects"] = []
            self.annotations[self.idx]["rects"].append(
                [float(rx0), float(ry0), float(rx1), float(ry1)])
            print(f"Frame {self.idx} : rect ajouté ({rx0:.0f},{ry0:.0f}) → ({rx1:.0f},{ry1:.0f})")
        else:
            r = np.hypot(x1 - x0, y1 - y0)
            if r < 5:
                self.fig.canvas.draw_idle()
                return
            if "circles" not in self.annotations[self.idx]:
                self.annotations[self.idx]["circles"] = []
            self.annotations[self.idx]["circles"].append([float(x0), float(y0), float(r)])
            print(f"Frame {self.idx} : cercle ajouté (cx={x0:.0f}, cy={y0:.0f}, r={r:.0f})")
        self._draw()

    # ------------------------------------------------------------------
    # Clavier
    # ------------------------------------------------------------------
    def _on_key(self, event):
        if event.key in ("right", "d", "enter"):
            if self.idx < self.n - 1:
                self.idx += 1
                self._draw()
        elif event.key in ("left", "a"):
            if self.idx > 0:
                self.idx -= 1
                self._draw()
        elif event.key == "f":
            self._toggle_flag()
        elif event.key == "m":
            self._toggle_mode()
        elif event.key == "c":
            self._clear_circles()
        elif event.key == "w":
            self._save()
        elif event.key in ("q", "escape"):
            self._save()
            plt.close(self.fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("log",           help="Chemin vers scan_log.json")
    parser.add_argument("--start",       type=int, default=0,    help="Index de départ (défaut: 0)")
    parser.add_argument("--max-frames",  type=int, default=None, help="Limite aux N premières frames")
    args = parser.parse_args()

    log_path = Path(args.log).resolve()
    if not log_path.exists():
        sys.exit(f"Fichier introuvable : {log_path}")

    with open(log_path) as f:
        log = json.load(f)

    if args.max_frames is not None:
        log = log[:args.max_frames]

    annotations_path = log_path.parent / "view_annotations.json"

    viewer = FrameViewer(log, root=_PROJECT_ROOT, annotations_path=annotations_path)
    viewer.idx = max(0, min(args.start, len(log) - 1))
    viewer._draw()
    plt.show()


if __name__ == "__main__":
    main()
