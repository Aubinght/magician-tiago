#!/usr/bin/env python3
"""
P03 — map-anything RGB-only + scale Astra + poses RTAB-Map → nuage scène

Deux modes de scale (--scale-mode) :
  per-frame : scale estimé indépendamment par frame (tous pixels Astra valides, sans limite 3m)
  global    : scale unique = médiane des scales per-frame → plus stable si modèle cohérent

Usage (env mapanything, Python 3.11) :
    /home/tiago/miniforge/envs/mapanything/bin/python tools/p03_mapanything_scene.py \\
        Results_frames_magician/20/05_18h33/scan_log.json \\
        --stride 9 --depth-max 6.0 --scale-mode both \\
        --out /tmp/p03_10frames.ply

    # --scale-mode both  → génère <out>_perframe.ply + <out>_global.ply
    # --scale-mode per-frame ou global → un seul fichier
    conda activate cloudspace && python /tmp/show_ply.py /tmp/p03_10frames_perframe.ply /tmp/p03_10frames_global.ply
"""

import argparse
import json
import struct
import sys
from pathlib import Path

import cv2
import numpy as np

FX, FY, CX, CY = 521.82, 521.83, 331.75, 236.73
W_ASTRA, H_ASTRA = 640, 480
K_ASTRA = np.array([[FX, 0, CX], [0, FY, CY], [0, 0, 1]], dtype=np.float32)

IR_ROWS_1 = (50, 128)
IR_ROWS_2 = (0, 15)
DEPTH_SCALE = 1000.0


def quat_to_rot(q_xyzw):
    x, y, z, w = q_xyzw
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-w*z),   2*(x*z+w*y)  ],
        [2*(x*y+w*z),   1-2*(x*x+z*z), 2*(y*z-w*x)  ],
        [2*(x*z-w*y),   2*(y*z+w*x),   1-2*(x*x+y*y)],
    ], dtype=np.float64)


def build_cam2world(translation, quaternion):
    T = np.eye(4, dtype=np.float64)
    T[:3, :3] = quat_to_rot(quaternion)
    T[:3, 3] = translation
    return T


def astra_mask_for_scale(depth_u16):
    """Pixels Astra valides pour ancrage scale — hors barre IR, sans limite de distance."""
    depth_m = depth_u16.astype(np.float32) / DEPTH_SCALE
    mask = (depth_u16 > 0).copy()
    mask[IR_ROWS_1[0]:IR_ROWS_1[1], :] = False
    mask[IR_ROWS_2[0]:IR_ROWS_2[1], :] = False
    return mask, depth_m


def estimate_scale(pts3d_cam, depth_m, mask):
    """scale = median(Z_astra[valid] / Z_ma_resized[valid]). Retourne (scale, n_anchor)."""
    z_ma = cv2.resize(pts3d_cam[:, :, 2].astype(np.float32),
                      (W_ASTRA, H_ASTRA), interpolation=cv2.INTER_LINEAR)
    anchor = mask & (z_ma > 0)
    n = int(anchor.sum())
    if n < 20:
        return None, n
    scale = float(np.median(depth_m[anchor] / z_ma[anchor]))
    return scale, n


def project_frame(pts3d_cam, conf, rgb, scale, T_cam2world, conf_thr, depth_max):
    """Applique scale, filtre, projette en coords monde. Retourne (pts_world, colors)."""
    H_out, W_out = pts3d_cam.shape[:2]
    pts_m = pts3d_cam * scale
    z_m = pts_m[:, :, 2]
    valid = (conf >= conf_thr) & (z_m > 0) & (z_m <= depth_max)
    if not valid.any():
        return None, None
    pts_flat = pts_m.reshape(-1, 3)[valid.reshape(-1)]
    rgb_r = cv2.resize(rgb, (W_out, H_out), interpolation=cv2.INTER_LINEAR)
    col_flat = rgb_r.reshape(-1, 3)[valid.reshape(-1)]
    R, t = T_cam2world[:3, :3], T_cam2world[:3, 3]
    pts_world = (R @ pts_flat.T).T + t
    return pts_world.astype(np.float32), col_flat


def save_ply(path, pts, colors):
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
                pts[i,0], pts[i,1], pts[i,2],
                int(colors[i,0]), int(colors[i,1]), int(colors[i,2])))
    print(f"  → {path}  ({n:,} points)")


def resolve_paths(scan_log_path, entry):
    scan_dir = scan_log_path.parent
    root = scan_log_path.parent
    while root.parent != root:
        if (root / "captured_data").exists():
            break
        root = root.parent

    def _r(rel):
        p = Path(rel)
        if p.is_absolute(): return p
        c = scan_dir / p
        if c.exists(): return c
        return root / p

    return _r(entry["rgb_path"]), _r(entry["depth_path"])


def run(scan_log_path, out_base, max_frames, conf_percentile, depth_max, scale_mode, stride,
        export_depths_dir=None, save_cache_dir=None, load_cache_dir=None):
    import os
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    import torch

    try:
        from mapanything.models import MapAnything
        from mapanything.utils.image import preprocess_inputs
    except ImportError as e:
        sys.exit(f"Import mapanything échoué : {e}")

    with open(scan_log_path) as f:
        log = json.load(f)
    if stride > 1:
        log = log[::stride]
    if max_frames:
        log = log[:max_frames]

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device : {device}  |  {len(log)} frames  |  scale-mode : {scale_mode}\n")

    # ── Passe 1 : inférence ou chargement cache ───────────────────────────────
    cache = []
    scales = []

    if load_cache_dir is not None:
        load_cache_dir = Path(load_cache_dir)
        print(f"Chargement cache depuis {load_cache_dir}…")
        for i, entry in enumerate(log):
            f = load_cache_dir / f"frame_{i:04d}.npz"
            if not f.exists():
                print(f"  [!] Cache manquant : {f.name}, skip")
                cache.append(None)
                continue
            d = np.load(f, allow_pickle=True)
            scale = float(d["scale"]) if d["scale"].ndim == 0 and not np.isnan(d["scale"]) else None
            conf_thr = float(d["conf_thr"])
            print(f"[{i+1}/{len(log)}] cache  scale={scale:.4f}  conf_p{conf_percentile}={conf_thr:.3f}")
            cache.append({"pts3d_cam": d["pts3d_cam"], "conf": d["conf"],
                          "rgb": d["rgb"], "T": d["T_cam2world"],
                          "conf_thr": conf_thr, "scale": scale,
                          "depth_path": str(d["depth_path"])})
            if scale is not None and scale > 0:
                scales.append(scale)
    else:
        print("Chargement map-anything…")
        model = MapAnything.from_pretrained("facebook/map-anything").to(device)
        model.eval()
        torch.cuda.empty_cache()

        if save_cache_dir is not None:
            save_cache_dir = Path(save_cache_dir)
            save_cache_dir.mkdir(parents=True, exist_ok=True)
            print(f"Cache sera sauvegardé dans {save_cache_dir}")

        for i, entry in enumerate(log):
            print(f"[{i+1}/{len(log)}] inférence…", end=" ", flush=True)

            rgb_path, depth_path = resolve_paths(scan_log_path, entry)
            bgr = cv2.imread(str(rgb_path))
            depth_u16 = cv2.imread(str(depth_path), cv2.IMREAD_UNCHANGED)
            if bgr is None or depth_u16 is None:
                print("skip (image manquante)")
                cache.append(None)
                continue

            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            T_cam2world = build_cam2world(entry["translation"], entry["quaternion"])

            with torch.no_grad():
                preds = model.infer(
                    preprocess_inputs([{"img": torch.from_numpy(rgb).float(),
                                        "intrinsics": torch.from_numpy(K_ASTRA)}]),
                    memory_efficient_inference=True,
                    use_amp=(device == "cuda"), amp_dtype="bf16",
                    apply_mask=True, mask_edges=True, ignore_depth_inputs=True,
                )

            pts3d_cam = preds[0]["pts3d_cam"].squeeze(0).detach().cpu().float().numpy()
            conf      = preds[0]["conf"].squeeze(0).detach().cpu().float().numpy()
            torch.cuda.empty_cache()

            mask, depth_m = astra_mask_for_scale(depth_u16)
            scale, n_anchor = estimate_scale(pts3d_cam, depth_m, mask)
            conf_thr = float(np.percentile(conf, conf_percentile))

            if scale is None and scales:
                scale = scales[-1]
                print(f"scale={scale:.4f}  ancres={n_anchor:,} (fallback)  conf_p{conf_percentile}={conf_thr:.3f}")
            elif scale is not None:
                print(f"scale={scale:.4f}  ancres={n_anchor:,}  conf_p{conf_percentile}={conf_thr:.3f}")
            else:
                print(f"scale=None  ancres={n_anchor:,}  skip")

            item = {"pts3d_cam": pts3d_cam, "conf": conf, "rgb": rgb,
                    "T": T_cam2world, "conf_thr": conf_thr, "scale": scale,
                    "depth_path": entry["depth_path"]}
            cache.append(item)
            if scale is not None and scale > 0:
                scales.append(scale)

            if save_cache_dir is not None:
                np.savez_compressed(
                    save_cache_dir / f"frame_{i:04d}.npz",
                    pts3d_cam=pts3d_cam, conf=conf, rgb=rgb,
                    T_cam2world=T_cam2world,
                    scale=np.float32(scale) if scale is not None else np.float32(np.nan),
                    conf_thr=np.float32(conf_thr),
                    depth_path=np.array(entry["depth_path"])
                )

    # ── Statistiques scales ───────────────────────────────────────────────────
    scales_arr = np.array(scales)
    global_scale = float(np.median(scales_arr))
    print(f"\nScales per-frame : min={scales_arr.min():.4f}  max={scales_arr.max():.4f}"
          f"  std={scales_arr.std():.4f}  médiane={global_scale:.4f}")

    # ── Passe 2 : projection avec les deux modes ──────────────────────────────
    modes = {"per-frame": None, "global": global_scale} if scale_mode == "both" else \
            {scale_mode: (global_scale if scale_mode == "global" else None)}

    # ── Export depth maps pour TSDF (optionnel) ──────────────────────────────
    if export_depths_dir is not None:
        export_depths_dir = Path(export_depths_dir)
        export_depths_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n── Export depth maps TSDF → {export_depths_dir} (scale per-frame + masque confiance) ──")
        n_exported = 0
        for item in cache:
            if item is None:
                continue
            # Scale per-frame (cohérent avec le PLY brut)
            scale = item["scale"] if item["scale"] is not None else global_scale
            pts_m = item["pts3d_cam"] * scale          # (H_out, W_out, 3) métriques
            z_m = pts_m[:, :, 2].astype(np.float32)    # depth en mètres
            # Masque confiance : pixels sous le seuil → depth=0 (invalide pour TSDF)
            conf_mask = item["conf"] < item["conf_thr"]
            z_m[conf_mask] = 0.0
            # Resize vers résolution Astra
            z_astra = cv2.resize(z_m, (W_ASTRA, H_ASTRA), interpolation=cv2.INTER_LINEAR)
            # Clip valeurs négatives ou invalides
            z_astra = np.clip(z_astra, 0, 65.535)
            depth_mm = (z_astra * 1000).astype(np.uint16)
            # Nommage compatible refusion_hires.py --mast3r-depth-dir
            stem_d = Path(item["depth_path"]).stem      # ex: snapshot_20260520_183416_depth
            out_name = stem_d + "_depth.png"
            cv2.imwrite(str(export_depths_dir / out_name), depth_mm)
            n_exported += 1
        print(f"  {n_exported} depth maps sauvegardées")
        print(f"\n  Commande TSDF (conda activate cloudspace) :")
        print(f"  python tools/refusion_hires.py {scan_log_path} \\")
        print(f"      --mast3r-depth-dir {export_depths_dir}/ \\")
        print(f"      --voxel 0.01 --depth-max {depth_max} --no-mesh --no-view")

    out_base = Path(out_base)
    suffix = out_base.suffix or ".ply"
    stem = out_base.stem

    for mode, g_scale in modes.items():
        print(f"\n── Mode {mode} ──")
        all_pts, all_rgb = [], []

        for item in cache:
            if item is None:
                continue
            scale = g_scale if g_scale is not None else item["scale"]
            if scale is None or scale <= 0:
                print(f"  scale invalide, skip")
                continue
            pts_w, cols = project_frame(
                item["pts3d_cam"], item["conf"], item["rgb"],
                scale, item["T"], item["conf_thr"], depth_max
            )
            if pts_w is not None:
                all_pts.append(pts_w)
                all_rgb.append(cols)

        if not all_pts:
            print("  Aucun point.")
            continue

        pts_all = np.concatenate(all_pts)
        rgb_all = np.concatenate(all_rgb)
        print(f"  Total : {len(pts_all):,} points")

        out_path = out_base.parent / f"{stem}_{mode.replace('-','')}{suffix}"
        save_ply(out_path, pts_all, rgb_all)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scan_log")
    parser.add_argument("--out", default="/tmp/p03_test.ply")
    parser.add_argument("--stride", type=int, default=1)
    parser.add_argument("--max-frames", type=int, default=None)
    parser.add_argument("--depth-max", type=float, default=6.0)
    parser.add_argument("--conf-percentile", type=int, default=10)
    parser.add_argument("--scale-mode", choices=["per-frame", "global", "both"], default="both")
    parser.add_argument("--export-depths", default=None,
                        help="Exporter les depth maps P03 (scale per-frame + masque conf) pour TSDF")
    parser.add_argument("--save-cache", default=None,
                        help="Sauvegarder pts3d_cam/conf/scale par frame (évite de relancer l'inférence)")
    parser.add_argument("--load-cache", default=None,
                        help="Charger le cache sauvegardé (skip inférence GPU)")
    args = parser.parse_args()

    path = Path(args.scan_log).resolve()
    if not path.exists():
        sys.exit(f"Introuvable : {path}")

    print(f"\n=== P03 — map-anything RGB-only scène ===")
    print(f"  stride={args.stride}  max_frames={args.max_frames}"
          f"  depth_max={args.depth_max}m  scale_mode={args.scale_mode}")

    run(path, args.out, args.max_frames, args.conf_percentile,
        args.depth_max, args.scale_mode, args.stride, args.export_depths,
        args.save_cache, args.load_cache)

    print(f"\nPour visualiser :")
    stem = Path(args.out).stem
    d    = Path(args.out).parent
    print(f"  conda activate cloudspace")
    if args.scale_mode == "both":
        print(f"  python /tmp/show_ply.py {d}/{stem}_perframe.ply {d}/{stem}_global.ply")
    else:
        print(f"  python /tmp/show_ply.py {d}/{stem}_{args.scale_mode.replace('-','')}.ply")


if __name__ == "__main__":
    main()
