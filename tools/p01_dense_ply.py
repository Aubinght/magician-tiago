#!/usr/bin/env python3
"""
p01_dense_ply.py — Nuage dense coloré depuis les chunks MASt3R en cache.

Recharge les chunks d'inférence depuis disque (pas de ré-inférence),
relance l'alignement global (~1-2 min GPU), extrait scene.get_pts3d()
qui sont GLOBALEMENT cohérents (pas de problème de scale par frame),
et exporte un PLY coloré.

Avantage vs per-frame depth maps : les pts3d sont dans le repère global
de l'optimiseur — scale identique pour toutes les frames.

Usage (Linux GPU, conda activate cloudspace) :
    python tools/p01_dense_ply.py \\
        Results_frames_magician/20/05_18h33/mast3r_frames/ \\
        --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth

Sortie :
    mast3r_dense_v01cm.ply  dans le dossier frames/ (ne remplace rien d'existant)
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional


def _cat_outputs(outputs):
    if not outputs:
        return {}
    import torch
    keys = outputs[0].keys()
    result = {}
    for k in keys:
        vals = [o[k] for o in outputs]
        if isinstance(vals[0], dict):
            result[k] = _cat_outputs(vals)
        elif isinstance(vals[0], list):
            result[k] = [item for sub in vals for item in sub]
        elif vals[0] is None:
            result[k] = None
        else:
            try:
                result[k] = torch.cat(vals, dim=0)
            except Exception as e:
                raise RuntimeError(f"_cat_outputs key={k!r}: {e}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames_dir",
                        help="Dossier mast3r_frames/ (doit contenir mast3r_chunk_cache/ et mast3r_poses.json)")
    parser.add_argument("--checkpoint",
                        default="checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth")
    parser.add_argument("--niter", type=int, default=150,
                        help="Itérations alignement global (défaut 150)")
    parser.add_argument("--conf-thr", type=float, default=1.5,
                        help="Seuil confiance MASt3R — plus élevé = moins de points mais plus propre (défaut 1.5)")
    parser.add_argument("--voxel", type=float, default=0.01,
                        help="Voxel downsampling final en mètres (défaut 0.01 = 1 cm)")
    parser.add_argument("--subsample", type=int, default=1,
                        help="Sous-échantillonnage pixels avant export (1=tous, 2=1/4) — réduit RAM")
    parser.add_argument("--tag", default="",
                        help="Suffixe ajouté au nom du PLY pour distinguer les runs (ex: run3_lc)")
    args = parser.parse_args()

    frames_dir = Path(args.frames_dir).resolve()
    cache_dir  = frames_dir / "mast3r_chunk_cache"
    poses_json = frames_dir / "mast3r_poses.json"

    if not cache_dir.exists():
        sys.exit(f"Cache introuvable : {cache_dir}\nLancer d'abord p01_run_mast3r.py")
    if not poses_json.exists():
        sys.exit(f"mast3r_poses.json introuvable — lancer d'abord p01_run_mast3r.py")

    with open(poses_json) as f:
        meta = json.load(f)
    scale_m     = meta["scale_m_per_unit"]
    image_names = meta["images"]
    image_size  = meta.get("image_size", 512)
    print(f"  scale_m_per_unit = {scale_m:.4f} m/unit (depuis mast3r_poses.json)")

    try:
        import torch
        import numpy as np
        import cv2
        import open3d as o3d
        from dust3r.cloud_opt import global_aligner, GlobalAlignerMode
        from dust3r.utils.image import load_images
    except ImportError as e:
        sys.exit(f"Import échoué : {e}\n(conda activate cloudspace + PYTHONPATH mast3r/dust3r)")

    # -- Charger chunks depuis disque
    chunk_files = sorted(cache_dir.glob("chunk_*.pt"))
    if not chunk_files:
        sys.exit(f"Aucun chunk .pt dans {cache_dir}")
    print(f"  {len(chunk_files)} chunks en cache — chargement...")
    chunks = []
    for cp in chunk_files:
        chunks.append(torch.load(str(cp), map_location="cpu", weights_only=False))
    output = _cat_outputs(chunks)
    del chunks
    print(f"  Chunks fusionnés.")

    # -- Alignement global
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"  Alignement global ({device}, {args.niter} iter)...")
    scene = global_aligner(
        output, device=device,
        mode=GlobalAlignerMode.PointCloudOptimizer,
        verbose=False,
    )
    loss = scene.compute_global_alignment(init="mst", niter=args.niter, schedule="cosine", lr=0.01)
    print(f"  Loss finale : {loss:.4f}")

    # -- Extraire pts3d (globalement cohérents) + confiance
    pts3d_list = scene.get_pts3d()   # list[(H,W,3)] MASt3R units

    try:
        conf_list = scene.get_conf()     # list[(H,W)] confiance
        use_conf = True
        print(f"  Confiance disponible — seuil {args.conf_thr}")
    except Exception:
        use_conf = False
        print("  Pas de confiance disponible — export sans filtre")

    # -- Charger images pour les couleurs (même résolution que les pts3d)
    print(f"  Chargement images ({len(image_names)} frames)...")
    imgs_loaded = load_images([str(frames_dir / n) for n in image_names], size=image_size)

    all_pts = []
    all_col = []

    for i, (pts_t, img_d) in enumerate(zip(pts3d_list, imgs_loaded)):
        pts_np  = pts_t.detach().cpu().numpy()   # (H, W, 3)
        H, W    = pts_np.shape[:2]

        # Couleur depuis load_images : dict avec 'img' tensor (1, 3, H, W), valeurs [-1, 1]
        img_t  = img_d['img'][0]                             # (3, H, W) float
        img_np = img_t.permute(1, 2, 0).numpy()              # (H, W, 3) float [-1,1]
        img_np = ((img_np + 1.0) / 2.0 * 255).clip(0, 255).astype(np.uint8)
        if img_np.shape[:2] != (H, W):
            img_np = cv2.resize(img_np, (W, H))

        # Masque confiance
        if use_conf:
            conf_np = conf_list[i].detach().cpu().numpy()    # (H, W)
            mask    = conf_np > args.conf_thr
        else:
            mask    = np.ones((H, W), dtype=bool)

        # Sous-échantillonnage
        if args.subsample > 1:
            pts_np = pts_np[::args.subsample, ::args.subsample]
            img_np = img_np[::args.subsample, ::args.subsample]
            mask   = mask[::args.subsample, ::args.subsample]

        pts_flat = pts_np[mask]   # (N, 3)
        col_flat = img_np[mask]   # (N, 3) uint8

        all_pts.append(pts_flat)
        all_col.append(col_flat)
        print(f"  frame {i+1:02d}/{len(pts3d_list)} — {mask.sum():,} pts", end="\r", flush=True)

    print()

    # -- Assembler + mise à l'échelle métrique
    pts_all = np.concatenate(all_pts, axis=0) * scale_m   # MASt3R units → mètres
    col_all = np.concatenate(all_col, axis=0).astype(np.float64) / 255.0

    print(f"  Points avant voxel : {len(pts_all):,}")
    print(f"  Bornes X [{pts_all[:,0].min():.2f}, {pts_all[:,0].max():.2f}] m")
    print(f"  Bornes Y [{pts_all[:,1].min():.2f}, {pts_all[:,1].max():.2f}] m")
    print(f"  Bornes Z [{pts_all[:,2].min():.2f}, {pts_all[:,2].max():.2f}] m")

    # -- Voxel downsampling
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts_all)
    pcd.colors = o3d.utility.Vector3dVector(col_all)
    if args.voxel > 0:
        pcd = pcd.voxel_down_sample(args.voxel)
        print(f"  Après voxel {args.voxel*100:.0f} cm : {len(pcd.points):,} points")

    # -- Sauvegarde
    conf_tag = f"_conf{args.conf_thr:.1f}".replace(".", "p")
    vox_tag  = f"_v{int(args.voxel*100):02d}cm"
    tag      = f"_{args.tag}" if args.tag else ""
    out_path = frames_dir / f"mast3r_dense{vox_tag}{conf_tag}{tag}.ply"
    o3d.io.write_point_cloud(str(out_path), pcd)
    print(f"\n  Nuage sauvegardé : {out_path}")
    print(f"  Comparer avec : scan_final_hires_v01cm_dmax30dm_norows50-128_norows0-15_q035_mesh.ply")


if __name__ == "__main__":
    main()
