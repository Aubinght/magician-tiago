#!/usr/bin/env python3
"""
diag_depth_noise.py — Diagnostic bruit capteur sur une ou plusieurs frames depth.

Quatre analyses sur chaque frame :
  1. Carte de profondeur (colormap) + RGB côte à côte
  2. Histogramme des valeurs depth (mm) — révèle les pics aberrants
  3. Carte des flying pixels (discontinuités depth > seuil)
  4. Carte du bruit local (écart-type 5×5) — montre où le capteur est instable

Usage:
    python tools/diag_depth_noise.py captured_data/snapshot_*_depth.png
    python tools/diag_depth_noise.py captured_data/snapshot_20260513_154157_depth.png
    python tools/diag_depth_noise.py captured_data/snapshot_*_depth.png --no-show --save-dir /tmp/diag
"""

import sys
import argparse
from pathlib import Path

import numpy as np
import cv2
import matplotlib
matplotlib.use("Agg")   # pas besoin d'écran pour générer les images
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

DEPTH_SCALE   = 1000.0   # mm → m
FLYING_THRESH = 0.10     # discontinuité depth > 10 cm = flying pixel candidat (en m)
LOCAL_WIN     = 5        # fenêtre écart-type local (pixels)


def load_depth(path: Path) -> np.ndarray | None:
    raw = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if raw is None:
        print(f"[!] Impossible de lire : {path}")
        return None
    if raw.dtype != np.uint16:
        print(f"[!] Encodage inattendu ({raw.dtype}) pour {path.name} — attendu uint16")
        return None
    return raw.astype(np.float32) / DEPTH_SCALE   # → mètres, 0 = invalide


def load_rgb(depth_path: Path) -> np.ndarray | None:
    rgb_path = Path(str(depth_path).replace("_depth.png", "_rgb.jpg"))
    if not rgb_path.exists():
        return None
    bgr = cv2.imread(str(rgb_path))
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB) if bgr is not None else None


def flying_pixel_mask(depth_m: np.ndarray, thresh: float = FLYING_THRESH) -> np.ndarray:
    """Pixels avec un voisin à plus de `thresh` m → candidat flying pixel."""
    valid = depth_m > 0
    dx = np.abs(np.diff(depth_m, axis=1, prepend=depth_m[:, :1]))
    dy = np.abs(np.diff(depth_m, axis=0, prepend=depth_m[:1, :]))
    return valid & ((dx > thresh) | (dy > thresh))


def local_std(depth_m: np.ndarray, win: int = LOCAL_WIN) -> np.ndarray:
    """Écart-type local dans une fenêtre win×win (seulement sur pixels valides)."""
    valid = (depth_m > 0).astype(np.float32)
    d     = depth_m.copy()
    d[depth_m == 0] = 0.0

    mean_d  = cv2.blur(d,     (win, win))
    mean_v  = cv2.blur(valid, (win, win))
    mean_v  = np.maximum(mean_v, 1e-6)
    mean_d /= mean_v      # moyenne locale sur pixels valides

    sq_diff = valid * (d - mean_d) ** 2
    var     = cv2.blur(sq_diff, (win, win)) / mean_v
    return np.sqrt(np.maximum(var, 0.0))


def analyze_frame(depth_path: Path, save_dir: Path | None, show: bool) -> dict:
    depth_m = load_depth(depth_path)
    if depth_m is None:
        return {}

    rgb = load_rgb(depth_path)
    H, W = depth_m.shape
    valid = depth_m > 0

    # --- Statistiques ---------------------------------------------------------
    d_valid = depth_m[valid]
    n_pixels    = H * W
    n_valid     = int(valid.sum())
    n_missing   = n_pixels - n_valid
    pct_missing = 100.0 * n_missing / n_pixels
    d_mean      = float(d_valid.mean())  if n_valid > 0 else 0.0
    d_std_global = float(d_valid.std()) if n_valid > 0 else 0.0
    d_median    = float(np.median(d_valid)) if n_valid > 0 else 0.0

    flying = flying_pixel_mask(depth_m)
    n_flying    = int(flying.sum())
    pct_flying  = 100.0 * n_flying / n_valid if n_valid > 0 else 0.0

    std_map = local_std(depth_m)
    noise_mean = float(std_map[valid].mean()) * 1000  # → mm
    noise_p95  = float(np.percentile(std_map[valid], 95)) * 1000 if n_valid > 0 else 0.0

    print(f"\n{'='*60}")
    print(f"  {depth_path.name}")
    print(f"  Résolution       : {W}×{H}  ({n_pixels:,} pixels)")
    print(f"  Pixels valides   : {n_valid:,}  ({100-pct_missing:.1f}%)")
    print(f"  Pixels manquants : {n_missing:,}  ({pct_missing:.1f}%)")
    print(f"  Profondeur       : médiane={d_median:.3f} m  moy={d_mean:.3f} m  "
          f"std_global={d_std_global:.3f} m")
    print(f"  Flying pixels    : {n_flying:,}  ({pct_flying:.1f}% des valides)")
    print(f"  Bruit local (5×5): moy={noise_mean:.1f} mm  p95={noise_p95:.1f} mm")

    # --- Figure ---------------------------------------------------------------
    fig = plt.figure(figsize=(18, 10))
    fig.suptitle(depth_path.name, fontsize=11)
    gs  = gridspec.GridSpec(2, 4, figure=fig, hspace=0.35, wspace=0.3)

    # 1. RGB (si dispo) ou placeholder
    ax_rgb = fig.add_subplot(gs[0, 0])
    if rgb is not None:
        ax_rgb.imshow(rgb)
        ax_rgb.set_title("RGB")
    else:
        ax_rgb.text(0.5, 0.5, "RGB\nnon trouvé", ha="center", va="center",
                    transform=ax_rgb.transAxes)
        ax_rgb.set_title("RGB (absent)")
    ax_rgb.axis("off")

    # 2. Depth colormap (valid uniquement)
    d_vis = depth_m.copy()
    d_vis[~valid] = np.nan
    ax_d = fig.add_subplot(gs[0, 1])
    vmax_d = float(d_valid.max()) if n_valid > 0 else 1.0
    im = ax_d.imshow(d_vis, cmap="turbo", vmin=0.3, vmax=min(vmax_d, 5.0))
    plt.colorbar(im, ax=ax_d, fraction=0.046, label="m")
    ax_d.set_title("Profondeur (m)")
    ax_d.axis("off")

    # 3. Pixels manquants
    ax_miss = fig.add_subplot(gs[0, 2])
    ax_miss.imshow(~valid, cmap="Reds", vmin=0, vmax=1)
    ax_miss.set_title(f"Pixels manquants\n({pct_missing:.1f}%  = {n_missing:,})")
    ax_miss.axis("off")

    # 4. Flying pixels
    ax_fly = fig.add_subplot(gs[0, 3])
    fly_vis = np.zeros_like(depth_m)
    fly_vis[flying] = 1.0
    ax_fly.imshow(fly_vis, cmap="hot", vmin=0, vmax=1)
    ax_fly.set_title(f"Flying pixels (Δdepth > {FLYING_THRESH*100:.0f} cm)\n"
                     f"({pct_flying:.1f}%  = {n_flying:,})")
    ax_fly.axis("off")

    # 5. Bruit local (std 5×5)
    ax_std = fig.add_subplot(gs[1, 0:2])
    std_vis = std_map.copy()
    std_vis[~valid] = np.nan
    im2 = ax_std.imshow(std_vis * 1000, cmap="hot", vmin=0, vmax=min(noise_p95 * 1.5, 30.0))
    plt.colorbar(im2, ax=ax_std, fraction=0.023, label="mm")
    ax_std.set_title(f"Bruit local σ 5×5  (moy={noise_mean:.1f} mm  p95={noise_p95:.1f} mm)")
    ax_std.axis("off")

    # 6. Histogramme depth
    ax_hist = fig.add_subplot(gs[1, 2:4])
    ax_hist.hist(d_valid, bins=200, color="steelblue", alpha=0.8, edgecolor="none")
    ax_hist.axvline(d_median, color="red",    lw=1.5, label=f"médiane {d_median:.3f} m")
    ax_hist.axvline(d_mean,   color="orange", lw=1.5, linestyle="--",
                    label=f"moyenne {d_mean:.3f} m")
    ax_hist.set_xlabel("Profondeur (m)")
    ax_hist.set_ylabel("Nombre de pixels")
    ax_hist.set_title("Histogramme des profondeurs")
    ax_hist.legend(fontsize=8)
    ax_hist.grid(True, alpha=0.3)

    plt.tight_layout()

    if save_dir is not None:
        save_dir.mkdir(parents=True, exist_ok=True)
        out = save_dir / (depth_path.stem + "_diag.png")
        fig.savefig(str(out), dpi=120, bbox_inches="tight")
        print(f"  Sauvegardé : {out}")

    if show:
        plt.show()
    plt.close(fig)

    return {
        "file":         depth_path.name,
        "n_valid":      n_valid,
        "pct_missing":  round(pct_missing, 2),
        "d_median_m":   round(d_median, 4),
        "d_std_m":      round(d_std_global, 4),
        "pct_flying":   round(pct_flying, 2),
        "noise_mean_mm": round(noise_mean, 2),
        "noise_p95_mm": round(noise_p95, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("depth_pngs", nargs="+", help="Fichiers *_depth.png à analyser")
    parser.add_argument("--save-dir", type=Path, default=Path("/tmp/diag_depth"),
                        help="Dossier pour les figures PNG (défaut: /tmp/diag_depth)")
    parser.add_argument("--no-save", action="store_true", help="Ne pas écrire les figures")
    parser.add_argument("--show",    action="store_true",
                        help="Afficher les figures interactivement (nécessite affichage)")
    args = parser.parse_args()

    save_dir = None if args.no_save else args.save_dir
    stats    = []

    for p in args.depth_pngs:
        path = Path(p)
        if not path.exists():
            print(f"[!] Introuvable : {p}")
            continue
        if not path.name.endswith("_depth.png"):
            print(f"[!] Pas un fichier _depth.png : {p}")
            continue
        result = analyze_frame(path, save_dir=save_dir, show=args.show)
        if result:
            stats.append(result)

    if len(stats) > 1:
        print(f"\n{'='*60}")
        print(f"  Résumé sur {len(stats)} frames :")
        noise_vals   = [s["noise_mean_mm"] for s in stats]
        flying_vals  = [s["pct_flying"]    for s in stats]
        missing_vals = [s["pct_missing"]   for s in stats]
        print(f"  Bruit local moyen  : {np.mean(noise_vals):.1f} mm  "
              f"(min={np.min(noise_vals):.1f}  max={np.max(noise_vals):.1f})")
        print(f"  Flying pixels moy  : {np.mean(flying_vals):.1f}%  "
              f"(max={np.max(flying_vals):.1f}%)")
        print(f"  Pixels manquants   : {np.mean(missing_vals):.1f}%  "
              f"(max={np.max(missing_vals):.1f}%)")

    if save_dir is not None and stats:
        print(f"\n  Figures dans : {save_dir}/")


if __name__ == "__main__":
    main()
