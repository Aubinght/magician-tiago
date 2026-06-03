"""
Dry run — validation de bout en bout de Maillon 4 sans robot physique.

Ce script reproduit la boucle complète de compute_magician_trajectory_tiago
en remplaçant le robot par :
  - FakeNavigationBridge   : navigation toujours réussie, sans SSH.
  - ScanLogCaptureProvider : replay des frames depuis un scan_log.json.
  - TSDFFusion             : intégration TSDF réelle sur les données enregistrées.

Il initialise MAGICIAN exactement comme run_magician_test.py le ferait pour
la scène tiago_room, mais sans charger de mesh GT (la scène réelle n'en a pas).

Usage
-----
    conda activate cloudspace
    python tiago_integration/run_dry_run.py 
        -c configs/test/test_tiago_room_config.json 
        --scan_log output_scan/13_05_20h40/scan_log.json 
        --output_dir output_dry_run/

Arguments
---------
-c / --config     : Config de test JSON (même format que test_local_config.json).
                    Défaut : configs/test/test_tiago_room_config.json
--scan_log        : Chemin vers le scan_log.json à rejouer.
                    Défaut : output_scan/13_05_20h40/scan_log.json
--output_dir      : Répertoire pour les .pt intermédiaires et les résultats.
                    Défaut : output_dry_run/
--n_poses         : Surcharge params.n_poses_in_trajectory (si fourni).
--start_cam_idx   : Index de la pose de départ dans la grille MAGICIAN.
                    Défaut : 0 (premier élément de settings.camera.start_positions).
--no_tsdf         : Désactiver l'intégration TSDF (sauvegarde .pt uniquement).
"""

from __future__ import annotations

import argparse
import gc
import json
import os
import sys

import torch

# Ce script est dans tiago_integration/ — la racine du repo est un niveau au-dessus.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)

# Patch torch.cuda.memory_summary (même patch que run_magician_test.py).
_orig_memory_summary = torch.cuda.memory_summary
def _safe_memory_summary(*args, **kwargs):
    try:
        return _orig_memory_summary(*args, **kwargs)
    except Exception:
        return ""
torch.cuda.memory_summary = _safe_memory_summary


# =============================================================================
# Imports MAGICIAN (après le patch)
# =============================================================================

from macarons.testers.magician_planning import (
    load_params,
    setup_test,
    setup_device,
)
from macarons.utility.macarons_utils import (
    Camera,
    Settings,
    Scene,
    look_at_view_transform,
    get_rgb_renderer,
)
from pytorch3d.renderer import FoVPerspectiveCameras

from tiago_integration import (
    TSDFFusion,
    CameraIntrinsics,
    FakeNavigationBridge,
    ScanLogCaptureProvider,
    compute_magician_trajectory_tiago,
)
from tiago_integration.mapanything_client import (
    DEFAULT_MA_PYTHON, MapAnythingClient, MapAnythingCaptureFnWrapper,
)


# =============================================================================
# Chemins et constantes
# =============================================================================

_CONFIGS_DIR = os.path.join(_ROOT, "configs", "test")
_WEIGHTS_DIR = os.path.join(_ROOT, "weights", "macarons")
_DATA_DIR    = os.path.join(_ROOT, "data")


# =============================================================================
# Initialisation scènes sans mesh GT
# =============================================================================

def setup_tiago_room_scenes(params, settings, device, test_resolution=0.05):
    """
    Équivalent de setup_test_scene() pour la scène réelle (sans mesh GT).

    gt_scene est créé mais laissé vide — pas de mesh GT disponible pour tiago_room.
    surface_scene, proxy_scene et covered_scene sont identiques à setup_test_scene.
    """
    scene_kwargs = dict(
        x_min                = settings.scene.x_min,
        x_max                = settings.scene.x_max,
        grid_l               = settings.scene.grid_l,
        grid_w               = settings.scene.grid_w,
        grid_h               = settings.scene.grid_h,
        n_proxy_points       = params.n_proxy_points,
        device               = device,
        view_state_n_elev    = params.view_state_n_elev,
        view_state_n_azim    = params.view_state_n_azim,
        mirrored_scene       = False,
        mirrored_axis        = None,
    )

    gt_scene = Scene(
        **scene_kwargs,
        cell_capacity    = params.surface_cell_capacity,
        cell_resolution  = test_resolution * params.scene_scale_factor,
        feature_dim      = 3,
    )

    covered_scene = Scene(
        **scene_kwargs,
        cell_capacity    = params.surface_cell_capacity,
        cell_resolution  = test_resolution * params.scene_scale_factor,
        feature_dim      = 1,
    )

    surface_scene = Scene(
        **scene_kwargs,
        cell_capacity    = params.surface_cell_capacity,
        cell_resolution  = None,
        feature_dim      = 1,
    )

    proxy_scene = Scene(
        **scene_kwargs,
        cell_capacity    = params.proxy_cell_capacity,
        cell_resolution  = params.proxy_cell_resolution,
        feature_dim      = 1,
        score_threshold  = params.score_threshold,
    )
    proxy_scene.initialize_proxy_points()

    return gt_scene, covered_scene, surface_scene, proxy_scene


# =============================================================================
# Initialisation caméra sans mesh GT
# =============================================================================

def setup_tiago_camera(
    params,
    settings,
    occupied_pose_data,
    start_cam_idx: int,
    device,
    training_frames_path: str,
) -> "Camera":
    """
    Initialise le Camera MAGICIAN pour la scène tiago_room.

    Identique à setup_test_camera() de magician_planning.py, sauf que
    camera.capture_image(mesh) n'est PAS appelé : la frame initiale sera
    fournie par capture_fn() au début de la boucle de trajectoire.

    Args
    ----
    params               : Paramètres MAGICIAN.
    settings             : Settings de la scène (chargé depuis settings.json).
    occupied_pose_data   : Tensor des poses occupées (from occupied_pose.pt).
    start_cam_idx        : Index de la pose de départ dans la grille.
    device               : Torch device.
    training_frames_path : Dossier où la Camera va stocker ses .pt (peut être
                           temporaire pour le dry run).

    Returns
    -------
    Camera MAGICIAN initialisée, prête pour compute_magician_trajectory_tiago.
    """
    os.makedirs(training_frames_path, exist_ok=True)

    # Caméra par défaut pour initialiser le renderer (identique à setup_test_camera)
    R, T = look_at_view_transform(
        [10 * params.scene_scale_factor],
        [30],
        [260],
    )
    fov_camera = FoVPerspectiveCameras(
        R=R, T=T, zfar=params.zfar, device=device,
    )

    renderer = get_rgb_renderer(
        image_height            = params.image_height,
        image_width             = params.image_width,
        ambient_light_intensity = params.ambient_light_intensity,
        cameras                 = fov_camera,
        device                  = device,
        max_faces_per_bin       = 200000,
    )

    camera = Camera(
        x_min                = settings.camera.x_min,
        x_max                = settings.camera.x_max,
        pose_l               = settings.camera.pose_l,
        pose_w               = settings.camera.pose_w,
        pose_h               = settings.camera.pose_h,
        pose_n_elev          = settings.camera.pose_n_elev,
        pose_n_azim          = settings.camera.pose_n_azim,
        n_interpolation_steps= params.n_interpolation_steps,
        zfar                 = params.zfar,
        renderer             = renderer,
        device               = device,
        contrast_factor      = settings.camera.contrast_factor,
        gathering_factor     = params.gathering_factor,
        occupied_pose_data   = occupied_pose_data,
        save_dir_path        = training_frames_path,
    )

    if isinstance(start_cam_idx, (list, tuple)):
        start_cam_idx = torch.tensor(start_cam_idx, device=device, dtype=torch.long)
    camera.initialize_camera(start_cam_idx=start_cam_idx)
    # Ne pas appeler camera.capture_image(mesh) — la frame initiale vient de capture_fn.

    return camera


# =============================================================================
# Chargement de la scène tiago_room
# =============================================================================

def load_tiago_room_scene(params, device) -> dict:
    """
    Charge les données de la scène tiago_room depuis data/scenes/tiago_room/.

    Returns
    -------
    dict avec clés : settings, occupied_pose_data, scene_name.
    """
    scene_dir    = os.path.join(_DATA_DIR, "scenes", "tiago_room")
    settings_path= os.path.join(scene_dir, "settings.json")
    pose_path    = os.path.join(scene_dir, "occupied_pose.pt")

    if not os.path.exists(settings_path):
        raise FileNotFoundError(
            f"settings.json introuvable : {settings_path}\n"
            "Lancer room_settings_generator.py pour générer la scène tiago_room."
        )

    with open(settings_path) as f:
        raw_settings = json.load(f)

    settings          = Settings(raw_settings, device, params.scene_scale_factor)
    occupied_pose_data = torch.load(pose_path, map_location=device, weights_only=False)

    return {
        'settings'          : settings,
        'occupied_pose_data': occupied_pose_data,
        'scene_name'        : 'tiago_room',
    }


# =============================================================================
# Point d'entrée
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Dry run — validation Maillon 4 sans robot physique."
    )
    parser.add_argument(
        "-c", "--config",
        default="configs/test/test_tiago_room_config.json",
        help="Config JSON de test (défaut : test_tiago_room_config.json).",
    )
    parser.add_argument(
        "--scan_log",
        default="output_scan/13_05_20h40/scan_log.json",
        help="scan_log.json à rejouer.",
    )
    parser.add_argument(
        "--output_dir",
        default="output_dry_run",
        help="Répertoire pour les .pt et résultats (défaut : output_dry_run/).",
    )
    parser.add_argument(
        "--n_poses",
        type=int,
        default=None,
        help="Surcharge params.n_poses_in_trajectory.",
    )
    parser.add_argument(
        "--start_cam_idx",
        type=int,
        default=None,
        help="Index de la pose de départ (défaut : settings.camera.start_positions[0]).",
    )
    parser.add_argument(
        "--no_tsdf",
        action="store_true",
        help="Désactiver l'intégration TSDF (test pipeline .pt uniquement).",
    )
    parser.add_argument(
        "--imagined_gaussians_dir",
        default=None,
        help="Si fourni, sauvegarde un PLY d'imagined gaussians à chaque step dans ce dossier.",
    )
    parser.add_argument(
        "--sensor_range",
        type=float,
        default=None,
        help="Surcharge sensor_range (MAGICIAN units, ex: 90=9m). Priorité sur la config JSON.",
    )
    parser.add_argument(
        "--replay_trajectory",
        default=None,
        help=(
            "JSON de trajectoire réelle (ex: Results_frames_magician/20/05_18h33/real_trajectory.json). "
            "Force la caméra à suivre la séquence enregistrée au lieu du beam search."
        ),
    )
    parser.add_argument(
        "--depth_override_dir",
        default=None,
        help=(
            "Si fourni, remplace depth_path de chaque frame par le fichier correspondant "
            "dans ce répertoire.  Convention de nommage : {stem_original_depth}_depth.png "
            "(compatible avec p03_mapanything_scene.py --export-depths)."
        ),
    )
    parser.add_argument(
        "--no_interactive",
        action="store_true",
        help="Désactiver la confirmation manuelle avant chaque pose (mode autonome).",
    )
    parser.add_argument(
        "--mapanything",
        action="store_true",
        help="Remplacer la depth Astra par map-anything RGB-only en temps réel. "
             "Active automatiquement --no_tsdf et sensor_range=60 (6m).",
    )
    parser.add_argument(
        "--mapanything_python",
        default=DEFAULT_MA_PYTHON,
        help=f"Chemin vers l'interpréteur Python de l'env mapanything (défaut : {DEFAULT_MA_PYTHON}).",
    )
    args = parser.parse_args()

    # ── Paramètres ────────────────────────────────────────────────────────────
    params_name  = os.path.join(_ROOT, "configs", "macarons", "macarons_default_training_config.json")
    weights_path = os.path.join(_WEIGHTS_DIR, "trained_macarons.pth")

    config_path = (
        args.config
        if os.path.isabs(args.config)
        else os.path.join(_ROOT, args.config)
    )
    with open(config_path) as f:
        test_config = json.load(f)

    params = load_params(params_name)
    params.jitter_probability  = 0.
    params.symmetry_probability= 0.
    params.anomaly_detection   = False
    params.numGPU              = test_config.get('numGPU', 0)
    params.data_path           = test_config.get('dataset_path', './data')
    params.jz                  = False
    params.WORLD_SIZE          = 1
    params.batch_size          = 1
    params.total_batch_size    = 1
    params.beam_width          = test_config.get('beam_width', 10)
    params.beam_steps          = test_config.get('beam_steps', 10)
    params.sensor_range        = test_config.get('sensor_range', params.sensor_range)
    if args.sensor_range is not None:
        params.sensor_range = args.sensor_range
    params.memory_dir_name     = "dry_run_memory"

    if args.mapanything:
        params.sensor_range = 60.0   # map-anything voit jusqu'à 6 m
        args.no_tsdf        = True   # TSDF dégrade avec MA (cf. P03 conclusion)
        # numGPU laissé tel quel : MAGICIAN garde le GPU, map-anything fait le swap CPU↔GPU à chaque frame

    if args.n_poses is not None:
        params.n_poses_in_trajectory = args.n_poses

    # ── Device et modèle ──────────────────────────────────────────────────────
    device = setup_device(params, None)
    print(f"\nDevice : {device}")

    print("\nChargement du modèle MAGICIAN…")
    _, macarons, _ = setup_test(params, weights_path, device)

    # ── Scène tiago_room ──────────────────────────────────────────────────────
    print("\nChargement de la scène tiago_room…")
    scene_data = load_tiago_room_scene(params, device)
    settings          = scene_data['settings']
    occupied_pose_data= scene_data['occupied_pose_data']

    # ── Chargement trajectoire replay (optionnel) ─────────────────────────────
    replay_pose_sequence = None
    if args.replay_trajectory is not None:
        replay_path = (
            args.replay_trajectory
            if os.path.isabs(args.replay_trajectory)
            else os.path.join(_ROOT, args.replay_trajectory)
        )
        with open(replay_path) as f:
            replay_data = json.load(f)
        replay_pose_sequence = replay_data["successful_navigations"]
        print(f"[Replay] Trajectoire chargée : {len(replay_pose_sequence)} poses depuis {replay_path}")
        # La pose de départ vient du JSON (liste 5D) sauf si --start_cam_idx la force
        if args.start_cam_idx is None and "start_cam_idx" in replay_data:
            start_cam_idx = replay_data["start_cam_idx"]  # liste 5D, acceptée par initialize_camera
            print(f"[Replay] start_cam_idx depuis JSON : {start_cam_idx}")
        else:
            start_cam_idx = None  # résolu ci-dessous
    else:
        start_cam_idx = None

    start_cam_idx = (
        args.start_cam_idx if args.start_cam_idx is not None
        else (start_cam_idx if start_cam_idx is not None else settings.camera.start_positions[0])
    )
    print(f"Start cam idx : {start_cam_idx}")

    # ── Setup scène MAGICIAN (sans mesh, donc gt_scene sera vide) ────────────
    test_resolution = test_config.get('test_resolution', 0.05)
    gc.collect()
    torch.cuda.empty_cache()

    gt_scene, covered_scene, surface_scene, proxy_scene = setup_tiago_room_scenes(
        params, settings, device, test_resolution=test_resolution,
    )

    # ── Camera ────────────────────────────────────────────────────────────────
    training_frames_path = os.path.join(args.output_dir, "frames_cache")
    camera = setup_tiago_camera(
        params, settings, occupied_pose_data,
        start_cam_idx, device, training_frames_path,
    )
    print(f"Camera pos: {camera.X_cam_history[0]}, view: {camera.V_cam_history[0]}")

    # ── TSDF ──────────────────────────────────────────────────────────────────
    tsdf = None
    if not args.no_tsdf:
        tsdf = TSDFFusion(
            x_min      = settings.scene.x_min,
            x_max      = settings.scene.x_max,
            voxel_size = test_resolution,
            use_gpu    = False,  # MAGICIAN occupe déjà le GPU
        )
        print(f"TSDFFusion initialisé (GPU={tsdf.use_gpu}, voxel={tsdf.voxel_size} m)")
    else:
        print("TSDF désactivé (--no_tsdf).")

    # ── Test doubles ──────────────────────────────────────────────────────────
    scan_log_path = (
        args.scan_log
        if os.path.isabs(args.scan_log)
        else os.path.join(_ROOT, args.scan_log)
    )

    bridge     = FakeNavigationBridge()
    _base_provider = ScanLogCaptureProvider(scan_log_path, loop=True)

    if args.depth_override_dir is not None:
        _override_dir = (
            args.depth_override_dir
            if os.path.isabs(args.depth_override_dir)
            else os.path.join(_ROOT, args.depth_override_dir)
        )
        if not os.path.isdir(_override_dir):
            raise FileNotFoundError(f"--depth_override_dir introuvable : {_override_dir}")

        def _make_override_provider(base, override_dir):
            def _capture(head_tilt_rad=None):
                result = base(head_tilt_rad)
                if result is None:
                    return None
                stem = os.path.splitext(os.path.basename(result['depth_path']))[0]
                override_path = os.path.join(override_dir, stem + "_depth.png")
                if not os.path.exists(override_path):
                    raise FileNotFoundError(
                        f"[depth_override] Fichier manquant : {override_path}\n"
                        f"  (depth_path original : {result['depth_path']})"
                    )
                result = dict(result)
                result['depth_path'] = override_path
                return result
            return _capture

        capture_fn = _make_override_provider(_base_provider, _override_dir)
        print(f"[depth_override] Remplacement depth_path activé → {_override_dir}")
    else:
        capture_fn = _base_provider

    intrinsics = CameraIntrinsics()

    # ── Map-anything (optionnel) ───────────────────────────────────────────────
    ma_client = None
    if args.mapanything:
        ma_tmp_dir = os.path.join(args.output_dir, "mapanything_depths")
        ma_client  = MapAnythingClient(server_python=args.mapanything_python)
        ma_client.start()
        capture_fn = MapAnythingCaptureFnWrapper(capture_fn, ma_client, ma_tmp_dir)
        print(f"[MapAnything] Actif — depths → {ma_tmp_dir}")
        print(f"[MapAnything] sensor_range=60 (6m), TSDF désactivé")

    print(f"\nScan log : {scan_log_path} ({len(_base_provider)} frames, loop=True)")
    print(f"Output dir : {os.path.abspath(args.output_dir)}")
    print(f"n_poses : {params.n_poses_in_trajectory}")

    # ── Boucle de trajectoire ─────────────────────────────────────────────────
    print("\n" + "="*60)
    print("DRY RUN — compute_magician_trajectory_tiago")
    print("="*60 + "\n")

    with torch.no_grad():
        results = compute_magician_trajectory_tiago(
            params, macarons, camera,
            gt_scene, surface_scene, proxy_scene, covered_scene,
            mesh=None, intersector=None,
            device=device, settings=settings,
            test_resolution    = test_resolution,
            use_perfect_depth_map = False,
            compute_collision  = False,
            tsdf               = tsdf,
            bridge             = bridge,
            capture_fn              = capture_fn,
            camera_intrinsics       = intrinsics,
            output_dir              = args.output_dir,
            interactive             = not args.no_interactive,
            imagined_gaussians_dir  = args.imagined_gaussians_dir,
            replay_pose_sequence    = replay_pose_sequence,
        )

    coverage_evolution, X_cam_history, V_cam_history, full_pc, _, _, run_stats = results

    # ── Rapport ───────────────────────────────────────────────────────────────
    print("\n" + "="*60)
    print("DRY RUN TERMINÉ")
    print("="*60)
    print(f"  Poses planifiées         : {len(camera.X_cam_history)}")
    print(f"  Appels bridge.execute    : {bridge.call_count}")
    print(f"  Points cloud total       : {full_pc.shape[0]}")
    print(f"  Couverture finale        : {coverage_evolution[-1]:.3f}")
    print(f"  Couverture évolution     : {[f'{c:.3f}' for c in coverage_evolution]}")

    # ── Sauvegarde résumé ─────────────────────────────────────────────────────
    os.makedirs(args.output_dir, exist_ok=True)
    summary = {
        'n_poses'            : len(camera.X_cam_history),
        'bridge_calls'       : bridge.call_count,
        'n_points_cloud'     : full_pc.shape[0],
        'coverage_evolution' : coverage_evolution,
        'scan_log'           : scan_log_path,
        'config'             : config_path,
    }
    summary_path = os.path.join(args.output_dir, "dry_run_summary.json")
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"\nRésumé sauvegardé : {summary_path}")

    if ma_client is not None:
        ma_client.stop()


if __name__ == '__main__':
    main()
