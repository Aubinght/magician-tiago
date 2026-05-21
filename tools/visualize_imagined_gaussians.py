"""
Visualise les Imagined Gaussians prédits par SconeOcc après un run réel.

Rejoue les .pt d'un dossier de run en reconstituant surface_scene et proxy_scene,
puis appelle SconeOcc pour obtenir les points 3D imaginés, et les visualise avec
Open3D superposés au nuage observé réel.

Usage (Mac — cpu uniquement)
-----
    python3 tools/visualize_imagined_gaussians.py \\
        --frames_dir Results_frames_magician/20/05_18h33 \\
        [--n_frames 90]          # nb max de frames à rejouer (défaut: toutes)
        [--skip_ply_overlay]     # ne pas superposer le PLY du run
        [--output_ply out.ply]   # exporter les Gaussians en PLY

Description des couleurs dans la visualisation
-----------------------------------------------
  Nuage observé           : couleurs RGB réelles
  Imagined Gaussians      : heatmap opacité → bleu (occ~0.5) → rouge (occ=1.0)
                            Plus rouge = plus certain d'être une surface imaginée
  Points hors champ       : gris clair (out_of_field, prob=0.5 par défaut)
"""

from __future__ import annotations

import argparse
import gc
import json
import os
import re
import sys

import torch
import torch.nn.functional as F

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)

_orig_memory_summary = torch.cuda.memory_summary
def _safe_memory_summary(*args, **kwargs):
    try:
        return _orig_memory_summary(*args, **kwargs)
    except Exception:
        return ""
torch.cuda.memory_summary = _safe_memory_summary

from pytorch3d.renderer import FoVPerspectiveCameras

from macarons.testers.magician_planning import (
    load_params,
    setup_test,
    setup_device,
)
from macarons.utility.macarons_utils import (
    fill_surface_scene,
    compute_scene_occupancy_probability_field,
)

from tiago_integration.run_dry_run import (
    load_tiago_room_scene,
    setup_tiago_room_scenes,
    setup_tiago_camera,
)
from tiago_integration.tsdf_fusion import voxel_deduplicate

_CONFIGS_DIR = os.path.join(_ROOT, "configs", "test")
_WEIGHTS_DIR = os.path.join(_ROOT, "weights", "macarons")


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _occ_to_color(occ: float) -> list[float]:
    """Heatmap bleu→rouge pour opacité ∈ [0.5, 1.0]."""
    t = max(0.0, min(1.0, (occ - 0.5) / 0.5))
    return [t, 0.0, 1.0 - t]


def load_and_preprocess_frame(pt_path: str, device, params):
    """Charge un .pt et applique les mêmes pré-traitements que process_real_frame."""
    frame = torch.load(pt_path, map_location=device, weights_only=False)
    depth = frame['zbuf'].to(device)   # (1, H, W, 1)
    mask  = frame['mask'].to(device)   # (1, H, W, 1) bool
    rgb   = frame['rgb'].to(device)    # (1, H, W, 3)
    R     = frame['R'].to(device)      # (1, 3, 3)
    T     = frame['T'].to(device)      # (1, 3)

    # Masque artefact barre IR Orbbec Astra S (double zone, standard 2026-05-21)
    if depth.shape[1] == 480:
        mask[:, 50:128, :, :] = False
        mask[:,  0: 15, :, :] = False

    tgt_h, tgt_w = params.image_height, params.image_width
    if depth.shape[1] != tgt_h or depth.shape[2] != tgt_w:
        depth = F.interpolate(
            depth.permute(0, 3, 1, 2), size=(tgt_h, tgt_w),
            mode='bilinear', align_corners=False,
        ).permute(0, 2, 3, 1)
        mask = F.interpolate(
            mask.float().permute(0, 3, 1, 2), size=(tgt_h, tgt_w), mode='nearest',
        ).permute(0, 2, 3, 1).bool()
        rgb = F.interpolate(
            rgb.permute(0, 3, 1, 2), size=(tgt_h, tgt_w),
            mode='bilinear', align_corners=False,
        ).permute(0, 2, 3, 1)

    return depth, mask, mask.clone(), rgb, R, T


# ──────────────────────────────────────────────────────────────────────────────
# Point d'entrée
# ──────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Visualise les Imagined Gaussians SconeOcc après un run réel."
    )
    parser.add_argument(
        "--frames_dir", required=True,
        help="Dossier contenant les frame_XXXX.pt du run (ex: Results_frames_magician/20/05_18h33).",
    )
    parser.add_argument(
        "-c", "--config",
        default="configs/test/test_tiago_room_config.json",
        help="Config JSON (défaut: test_tiago_room_config.json).",
    )
    parser.add_argument(
        "--n_frames", type=int, default=None,
        help="Nombre max de frames à rejouer (défaut: toutes).",
    )
    parser.add_argument(
        "--skip_ply_overlay", action="store_true",
        help="Ne pas superposer le meilleur PLY du dossier.",
    )
    parser.add_argument(
        "--output_ply", default=None,
        help="Exporter les Gaussians imaginés en PLY (optionnel).",
    )
    parser.add_argument(
        "--start_cam_idx", type=int, default=None,
        help="Index de la pose de départ dans la grille MAGICIAN.",
    )
    args = parser.parse_args()

    frames_dir = (
        args.frames_dir if os.path.isabs(args.frames_dir)
        else os.path.join(_ROOT, args.frames_dir)
    )

    # ── Charger les .pt triés numériquement ──────────────────────────────────
    all_pts = sorted(
        [
            os.path.join(frames_dir, f)
            for f in os.listdir(frames_dir)
            if re.match(r'frame_\d+\.pt$', f)
        ],
        key=lambda p: int(re.search(r'(\d+)', os.path.basename(p)).group(1)),
    )
    if not all_pts:
        sys.exit(f"Aucun frame_XXXX.pt trouvé dans : {frames_dir}")

    if args.n_frames is not None:
        all_pts = all_pts[: args.n_frames]

    print(f"\nFrames à rejouer : {len(all_pts)}  ({os.path.basename(all_pts[0])} → {os.path.basename(all_pts[-1])})")

    # ── Paramètres ────────────────────────────────────────────────────────────
    params_name  = os.path.join(_ROOT, "configs", "macarons", "macarons_default_training_config.json")
    weights_path = os.path.join(_WEIGHTS_DIR, "trained_macarons.pth")
    config_path = (
        args.config if os.path.isabs(args.config)
        else os.path.join(_ROOT, args.config)
    )
    with open(config_path) as f:
        test_config = json.load(f)

    params = load_params(params_name)
    params.jitter_probability   = 0.
    params.symmetry_probability = 0.
    params.anomaly_detection    = False
    params.numGPU               = test_config.get('numGPU', 0)
    params.data_path            = test_config.get('dataset_path', './data')
    params.jz                   = False
    params.WORLD_SIZE           = 1
    params.batch_size           = 1
    params.total_batch_size     = 1
    params.sensor_range         = test_config.get('sensor_range', params.sensor_range)
    params.memory_dir_name      = "viz_gaussians_memory"

    # ── Device et modèle ──────────────────────────────────────────────────────
    device = setup_device(params, None)
    print(f"Device : {device}")

    print("Chargement du modèle MAGICIAN…")
    _, macarons, _ = setup_test(params, weights_path, device)

    # ── Scène tiago_room ──────────────────────────────────────────────────────
    print("Chargement de la scène tiago_room…")
    scene_data        = load_tiago_room_scene(params, device)
    settings          = scene_data['settings']
    occupied_pose_data= scene_data['occupied_pose_data']

    test_resolution = test_config.get('test_resolution', 0.05)
    start_cam_idx = (
        args.start_cam_idx if args.start_cam_idx is not None
        else settings.camera.start_positions[0]
    )

    gc.collect()
    torch.cuda.empty_cache()

    gt_scene, covered_scene, surface_scene, proxy_scene = setup_tiago_room_scenes(
        params, settings, device, test_resolution=test_resolution,
    )

    import tempfile
    _tmp_frames = tempfile.mkdtemp(prefix="viz_gaussians_")
    camera = setup_tiago_camera(
        params, settings, occupied_pose_data,
        start_cam_idx, device, _tmp_frames,
    )
    print(f"Camera initialisée (start_cam_idx={start_cam_idx})")

    # ── Buffers d'accumulation ────────────────────────────────────────────────
    full_pc        = torch.zeros(0, 3, device=device)
    full_pc_colors = torch.zeros(0, 3, device=device)

    # ── Boucle de replay ─────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("REPLAY — accumulation surface_scene + proxy_scene")
    print(f"{'='*60}\n")

    for pose_i, pt_path in enumerate(all_pts):
        fname = os.path.basename(pt_path)
        if pose_i % 10 == 0:
            print(f"  Frame {pose_i}/{len(all_pts)}  ({fname})")

        # Recompute surface toutes les N frames (identique au run réel)
        if pose_i > 0 and pose_i % params.recompute_surface_every_n_loop == 0:
            print(f"  → fill_surface_scene (voxel-dedup, {full_pc.shape[0]} pts)…")
            surface_pts = voxel_deduplicate(full_pc, voxel_size=test_resolution)
            fill_surface_scene(
                surface_scene,
                surface_pts,
                random_sampling_max_size        = params.n_gt_surface_points,
                min_n_points_per_cell_fill      = 3,
                progressive_fill                = params.progressive_fill,
                max_n_points_per_fill           = params.max_points_per_progressive_fill,
            )

        depth, mask, error_mask, rgb, R, T = load_and_preprocess_frame(pt_path, device, params)

        # Mettre à jour camera.fov_camera depuis la pose FK réelle du frame
        fov_camera = FoVPerspectiveCameras(R=R, T=T, zfar=camera.zfar, device=device)
        camera.fov_camera   = fov_camera
        camera.fov_camera_0 = fov_camera

        X_cam = fov_camera.get_camera_center()

        part_pc, part_pc_features = camera.compute_partial_point_cloud(
            depth           = depth,
            mask            = (mask * error_mask).bool(),
            images          = rgb,
            fov_cameras     = fov_camera,
            gathering_factor= params.gathering_factor * 2,
            fov_range       = params.sensor_range,
        )

        fov_proxy_points, fov_proxy_mask = camera.get_points_in_fov(
            proxy_scene.proxy_points,
            return_mask = True,
            fov_camera  = None,   # utilise camera.fov_camera (mis à jour ci-dessus)
            fov_range   = params.sensor_range,
        )

        sgn_dists = None
        if fov_proxy_mask.any():
            sgn_dists = camera.get_signed_distance_to_depth_maps(
                pts       = fov_proxy_points,
                depth_maps= depth,
                mask      = mask,
                fov_camera= None,
            )

        # Mise à jour scenes
        part_pc_features_zero = torch.zeros(len(part_pc), 1, device=device)
        covered_scene.fill_cells(part_pc, features=part_pc_features_zero)
        surface_scene.fill_cells(part_pc, features=part_pc_features_zero)
        full_pc        = torch.vstack((full_pc,        part_pc))
        full_pc_colors = torch.vstack((full_pc_colors, part_pc_features))

        if fov_proxy_mask.any():
            fov_proxy_indices = proxy_scene.get_proxy_indices_from_mask(fov_proxy_mask)
            proxy_scene.fill_cells(
                fov_proxy_points,
                features=fov_proxy_indices.view(-1, 1),
            )
            proxy_scene.update_proxy_view_states(
                camera, fov_proxy_mask,
                signed_distances    = sgn_dists,
                distance_to_surface = None,
                X_cam               = X_cam,
            )
            proxy_scene.update_proxy_supervision_occ(
                fov_proxy_mask, sgn_dists, tol=params.carving_tolerance,
            )
            proxy_scene.update_proxy_out_of_field(fov_proxy_mask)

        surface_scene.set_all_features_to_value(value=1.)

    # Fill final
    print(f"\nfill_surface_scene final ({full_pc.shape[0]} pts)…")
    surface_pts = voxel_deduplicate(full_pc, voxel_size=test_resolution)
    fill_surface_scene(
        surface_scene,
        surface_pts,
        random_sampling_max_size        = params.n_gt_surface_points,
        min_n_points_per_cell_fill      = 3,
        progressive_fill                = params.progressive_fill,
        max_n_points_per_fill           = params.max_points_per_progressive_fill,
    )

    # ── SconeOcc → Imagined Gaussians ─────────────────────────────────────────
    print("\nSconeOcc — compute_scene_occupancy_probability_field…")
    with torch.no_grad():
        X_world, _, occ_probs = compute_scene_occupancy_probability_field(
            params, macarons.scone, camera, surface_scene, proxy_scene, device,
        )

    # Points imaginés (proba > 0.5)
    mask_imagined    = occ_probs.squeeze() > 0.5
    imagined_pts     = X_world[mask_imagined].cpu()
    imagined_occ     = occ_probs[mask_imagined].squeeze().cpu()

    # Points hors champ (proba = 0.5 par défaut)
    oof_mask = (proxy_scene.out_of_field > 0.)[..., 0]
    oof_pts  = proxy_scene.proxy_points[oof_mask].cpu()

    print(f"\nRésultats SconeOcc :")
    print(f"  Points imaginés (occ > 0.5) : {imagined_pts.shape[0]}")
    print(f"  Points hors champ            : {oof_pts.shape[0]}")
    print(f"  Nuage observé                : {full_pc.shape[0]}")

    # ── Export PLY des Gaussians ──────────────────────────────────────────────
    if args.output_ply:
        import open3d as o3d
        pcd_gauss = o3d.geometry.PointCloud()
        pts_np    = imagined_pts.numpy()
        scale     = params.scene_scale_factor          # MAGICIAN units → mètres
        pcd_gauss.points = o3d.utility.Vector3dVector(pts_np / scale)
        colors_np = torch.stack(
            [torch.tensor(_occ_to_color(v.item())) for v in imagined_occ]
        ).numpy()
        pcd_gauss.colors = o3d.utility.Vector3dVector(colors_np)
        o3d.io.write_point_cloud(args.output_ply, pcd_gauss)
        print(f"\nGaussians exportés : {args.output_ply}")

    # ── Visualisation Open3D ──────────────────────────────────────────────────
    try:
        import open3d as o3d
    except ImportError:
        print("\nopen3d non disponible — visualisation ignorée.")
        print("Installer avec : pip install open3d")
        return

    geometries = []
    scale = params.scene_scale_factor   # MAGICIAN units → mètres

    # 1. Nuage observé (RGB)
    if full_pc.shape[0] > 0:
        pcd_obs = o3d.geometry.PointCloud()
        pcd_obs.points = o3d.utility.Vector3dVector((full_pc / scale).cpu().numpy())
        colors_obs = full_pc_colors.cpu().numpy().clip(0, 1)
        pcd_obs.colors = o3d.utility.Vector3dVector(colors_obs)
        geometries.append(pcd_obs)

    # 2. Imagined Gaussians (heatmap bleu→rouge)
    if imagined_pts.shape[0] > 0:
        pcd_imag = o3d.geometry.PointCloud()
        pcd_imag.points = o3d.utility.Vector3dVector((imagined_pts / scale).numpy())
        colors_imag = torch.stack(
            [torch.tensor(_occ_to_color(v.item())) for v in imagined_occ]
        ).numpy()
        pcd_imag.colors = o3d.utility.Vector3dVector(colors_imag)
        geometries.append(pcd_imag)

    # 3. Points hors champ (gris clair)
    if oof_pts.shape[0] > 0:
        pcd_oof = o3d.geometry.PointCloud()
        pcd_oof.points = o3d.utility.Vector3dVector((oof_pts / scale).numpy())
        pcd_oof.paint_uniform_color([0.8, 0.8, 0.8])
        geometries.append(pcd_oof)

    # 4. Overlay PLY du meilleur scan (si présent)
    if not args.skip_ply_overlay:
        ply_candidates = sorted(
            [f for f in os.listdir(frames_dir) if f.startswith('s_BEST') and f.endswith('.ply')],
        )
        if not ply_candidates:
            ply_candidates = sorted(
                [f for f in os.listdir(frames_dir) if f.endswith('.ply')]
            )
        if ply_candidates:
            best_ply = os.path.join(frames_dir, ply_candidates[0])
            print(f"\nOverlay PLY : {ply_candidates[0]}")
            pcd_ply = o3d.io.read_point_cloud(best_ply)
            pcd_ply.paint_uniform_color([0.6, 0.6, 0.6])
            geometries.append(pcd_ply)

    print("\nOuverture Open3D…")
    print("  Nuage observé    : couleurs RGB")
    print("  Imagined Gaussians : bleu (occ~0.5) → rouge (occ=1.0)")
    print("  Hors champ        : gris clair")
    print("  Scan PLY          : gris (si overlay)")

    o3d.visualization.draw_geometries(
        geometries,
        window_name="MAGICIAN — Imagined Gaussians",
        width=1280, height=800,
        point_show_normal=False,
    )


if __name__ == '__main__':
    main()