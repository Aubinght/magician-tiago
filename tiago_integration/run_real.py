"""
Robot réel — boucle MAGICIAN complète sur TIAGo physique.

Ce script est l'équivalent de run_dry_run.py pour le déploiement réel.
Il remplace les test doubles par les implémentations production :
  - MagicianTiagoBridge   : navigation SSH vers TIAGo.
  - RobotCaptureProvider  : capture RGB-D + pose FK depuis TIAGo.

Le mode interactif (--interactive, activé par défaut) demande confirmation
avant chaque déplacement : [ENTRÉE] confirmer, [s] passer, [q] quitter.

Usage
-----
    conda activate cloudspace
    python tiago_integration/run_real.py \\
        --host 10.68.0.1 \\
        --config configs/test/test_tiago_room_config.json

    # Avec output_dir explicite (sinon auto-généré dans Results_frames_magician/)
    python tiago_integration/run_real.py --host 10.68.0.1 \\
        --output_dir Results_frames_magician/DD/MM_HHhMM/

Arguments
---------
--host              : IP du robot TIAGo (défaut : 10.68.0.1)
--user              : Utilisateur SSH (défaut : pal)
-c / --config       : Config JSON (défaut : test_tiago_room_config.json)
--output_dir        : Répertoire de sortie (défaut : auto Results_frames_magician/DD/MM_HHhMM/)
--n_poses           : Surcharge params.n_poses_in_trajectory
--start_cam_idx     : Index de la pose de départ dans la grille MAGICIAN
--no_tsdf           : Désactiver l'intégration TSDF
--no_interactive    : Désactiver la confirmation manuelle avant chaque pose
--save_tsdf_every N : Dumper un PLY TSDF partiel tous les N steps (0 = désactivé)
--mapanything       : Remplacer la depth Astra par map-anything RGB-only (sensor_range→6m, TSDF désactivé)
--mapanything_python: Chemin vers l'interpréteur Python de l'env mapanything

Structure de sortie (dans output_dir/)
--------------------------------------
    frame_XXXX.pt           ← captures RGB-D + pose MAGICIAN
    scan_log.json           ← poses RTAB-Map + chemins images (incrémental)
    real_run_summary.json   ← stats run (incrémental, partial=true en cours)
    decisions_log.json      ← décisions beam search par step (incrémental)
    imagined_gaussians/     ← PLY imagined gaussians par step
        step_0000.ply
        step_0001.ply …
    tsdf_snapshots/         ← PLY TSDF partiel tous les N steps (si --save_tsdf_every)
        tsdf_step_0005.ply …
    frames_cache/           ← frames synthétiques MAGICIAN (vide en mode réel)
"""

from __future__ import annotations

import argparse
import datetime
import gc
import getpass
import json
import math
import os
import sys

import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "tiago_commandes"))

# Patch torch.cuda.memory_summary (même patch que run_magician_test.py).
_orig_memory_summary = torch.cuda.memory_summary
def _safe_memory_summary(*args, **kwargs):
    try:
        return _orig_memory_summary(*args, **kwargs)
    except Exception:
        return ""
torch.cuda.memory_summary = _safe_memory_summary


# =============================================================================
# Imports MAGICIAN
# =============================================================================

from macarons.testers.magician_planning import load_params, setup_test, setup_device
from macarons.utility.macarons_utils import (
    Camera, Settings, Scene,
    look_at_view_transform, get_rgb_renderer,
)
from pytorch3d.renderer import FoVPerspectiveCameras

from tiago_integration import TSDFFusion, CameraIntrinsics, compute_magician_trajectory_tiago
from tiago_integration.capture_provider import RobotCaptureProvider
from tiago_integration.mapanything_client import (
    DEFAULT_MA_PYTHON, MapAnythingClient, MapAnythingCaptureFnWrapper,
)

from telecommande.client import TiagoClient
from magician_bridge import MagicianTiagoBridge


# =============================================================================
# Constantes chemins
# =============================================================================

_CONFIGS_DIR = os.path.join(_ROOT, "configs", "test")
_WEIGHTS_DIR = os.path.join(_ROOT, "weights", "macarons")
_DATA_DIR    = os.path.join(_ROOT, "data")


# =============================================================================
# Helpers scène / caméra (copiés depuis run_dry_run.py — sans mesh GT)
# =============================================================================

def setup_tiago_room_scenes(params, settings, device, test_resolution=0.05):
    scene_kwargs = dict(
        x_min             = settings.scene.x_min,
        x_max             = settings.scene.x_max,
        grid_l            = settings.scene.grid_l,
        grid_w            = settings.scene.grid_w,
        grid_h            = settings.scene.grid_h,
        n_proxy_points    = params.n_proxy_points,
        device            = device,
        view_state_n_elev = params.view_state_n_elev,
        view_state_n_azim = params.view_state_n_azim,
        mirrored_scene    = False,
        mirrored_axis     = None,
    )
    gt_scene = Scene(
        **scene_kwargs,
        cell_capacity   = params.surface_cell_capacity,
        cell_resolution = test_resolution * params.scene_scale_factor,
        feature_dim     = 3,
    )
    covered_scene = Scene(
        **scene_kwargs,
        cell_capacity   = params.surface_cell_capacity,
        cell_resolution = test_resolution * params.scene_scale_factor,
        feature_dim     = 1,
    )
    surface_scene = Scene(
        **scene_kwargs,
        cell_capacity   = params.surface_cell_capacity,
        cell_resolution = None,
        feature_dim     = 1,
    )
    proxy_scene = Scene(
        **scene_kwargs,
        cell_capacity      = params.proxy_cell_capacity,
        cell_resolution    = params.proxy_cell_resolution,
        feature_dim        = 1,
        score_threshold    = params.score_threshold,
    )
    proxy_scene.initialize_proxy_points()
    return gt_scene, covered_scene, surface_scene, proxy_scene


def setup_tiago_camera(params, settings, occupied_pose_data, start_cam_idx, device, frames_path):
    os.makedirs(frames_path, exist_ok=True)
    R, T = look_at_view_transform(
        [10 * params.scene_scale_factor], [30], [260],
    )
    fov_camera = FoVPerspectiveCameras(R=R, T=T, zfar=params.zfar, device=device)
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
        save_dir_path        = frames_path,
    )
    camera.initialize_camera(start_cam_idx=start_cam_idx)
    return camera


def load_tiago_room_scene(params, device):
    scene_dir     = os.path.join(_DATA_DIR, "scenes", "tiago_room")
    settings_path = os.path.join(scene_dir, "settings.json")
    pose_path     = os.path.join(scene_dir, "occupied_pose.pt")
    if not os.path.exists(settings_path):
        raise FileNotFoundError(
            f"settings.json introuvable : {settings_path}\n"
            "Lancer room_settings_generator.py pour générer la scène tiago_room."
        )
    with open(settings_path) as f:
        raw_settings = json.load(f)
    settings           = Settings(raw_settings, device, params.scene_scale_factor)
    occupied_pose_data = torch.load(pose_path, map_location=device, weights_only=False)
    return {'settings': settings, 'occupied_pose_data': occupied_pose_data}


# =============================================================================
# Wrapper de logging — sauvegarde scan_log.json après chaque capture
# =============================================================================

class _LoggingCaptureFn:
    """
    Wraps n'importe quel CaptureFn et enregistre chaque CaptureResult dans
    scan_log.json après chaque appel réussi.  Format compatible avec
    ScanLogCaptureProvider et room_scan_manual.py.
    """

    def __init__(self, inner, scan_log_path: str) -> None:
        self._inner    = inner
        self._path     = scan_log_path
        self._entries  = []
        os.makedirs(os.path.dirname(scan_log_path), exist_ok=True)
        if os.path.exists(scan_log_path):
            with open(scan_log_path) as f:
                self._entries = json.load(f)
            print(f"[ScanLog] Reprise — {len(self._entries)} frames existantes dans {scan_log_path}")

    def __call__(self, head_tilt_rad=None):
        result = self._inner(head_tilt_rad=head_tilt_rad)
        if result is not None:
            self._entries.append({
                'translation'        : result['translation'],
                'quaternion'         : result['quaternion'],
                'rgb_path'           : result['rgb_path'],
                'depth_path'         : result['depth_path'],
                'head_joints'        : result.get('head_joints', {'head_1': None, 'head_2': None}),
                'pose_source'        : result.get('pose_source', 'fk'),
                'commanded_tilt_rad' : head_tilt_rad,
            })
            with open(self._path, 'w') as f:
                json.dump(self._entries, f, indent=2)
        return result


# =============================================================================
# Post-traitement 3D automatique
# =============================================================================

def _auto_generate_3d(scan_log_path: str, output_dir: str) -> None:
    """Génère automatiquement hires PLY + mesh Poisson à la fin d'un run réel."""
    import sys
    from pathlib import Path

    tools_dir = str(Path(__file__).parent.parent / 'tools')
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)

    try:
        import open3d as o3d
        from refusion_hires import refusion, make_mesh as _make_mesh
    except ImportError as e:
        print(f"[PostTraitement] open3d non disponible, génération ignorée : {e}")
        return

    log_path = Path(scan_log_path).resolve()
    if not log_path.exists():
        print(f"[PostTraitement] scan_log.json introuvable : {log_path}")
        return

    out_dir = Path(output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "="*60)
    print("POST-TRAITEMENT 3D AUTOMATIQUE")
    print("="*60)

    # ── 1. Re-fusion TSDF hires 2 cm ─────────────────────────────────────────
    print("\n=== Re-fusion TSDF 2 cm ===")
    try:
        pcd = refusion(log_path, voxel=0.02, depth_max=4.0)
        pcd_out = out_dir / "scan_final_hires_v02cm.ply"
        o3d.io.write_point_cloud(str(pcd_out), pcd)
        print(f"  Nuage sauvegardé : {pcd_out}")
    except Exception as e:
        print(f"[PostTraitement] Re-fusion échouée : {e}")
        return

    # ── 2. Mesh Poisson depth=7, quantile=0.15 ────────────────────────────────
    print("\n=== Mesh Poisson (depth=7, quantile=0.15) ===")
    try:
        mesh = _make_mesh(pcd, poisson_depth=7, density_quantile=0.15)
        mesh_out = out_dir / "scan_final_hires_v02cm_mesh.ply"
        o3d.io.write_triangle_mesh(str(mesh_out), mesh)
        print(f"  Mesh sauvegardé  : {mesh_out}")
    except Exception as e:
        print(f"[PostTraitement] Génération mesh échouée : {e}")

    print("="*60)


# =============================================================================
# Point d'entrée
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="MAGICIAN — boucle autonome sur TIAGo physique."
    )
    parser.add_argument("--host",   default="10.68.0.1",
                        help="IP du robot TIAGo (défaut : 10.68.0.1)")
    parser.add_argument("--user",   default="pal",
                        help="Utilisateur SSH (défaut : pal)")
    parser.add_argument("-c", "--config",
                        default="configs/test/test_tiago_room_config.json")
    parser.add_argument("--output_dir", default=None,
                        help="Répertoire de sortie (défaut : auto Results_frames_magician/DD/MM_HHhMM/)")
    parser.add_argument("--n_poses",    type=int, default=None)
    parser.add_argument("--start_cam_idx", type=int, default=None)
    parser.add_argument("--no_tsdf",    action="store_true")
    parser.add_argument("--no_interactive", action="store_true",
                        help="Désactiver la confirmation manuelle (mode autonome total).")
    parser.add_argument("--view", action="store_true",
                        help="Ouvrir une fenêtre Open3D de visualisation temps réel du TSDF.")
    parser.add_argument("--save_tsdf_every", type=int, default=0,
                        help="Dumper un PLY TSDF dans tsdf_snapshots/ tous les N steps (0 = désactivé).")
    parser.add_argument("--mapanything", action="store_true",
                        help="Remplacer la depth Astra par map-anything RGB-only. "
                             "Active automatiquement --no_tsdf et sensor_range=60 (6m).")
    parser.add_argument("--mapanything_python", default=DEFAULT_MA_PYTHON,
                        help="Chemin vers l'interpréteur Python de l'env mapanything "
                             f"(défaut : {DEFAULT_MA_PYTHON}).")
    args = parser.parse_args()

    # ── Output dir auto-timestampé ─────────────────────────────────────────────
    if args.output_dir is None:
        now = datetime.datetime.now()
        args.output_dir = os.path.join(
            _ROOT, "Results_frames_magician",
            now.strftime("%d"),
            now.strftime("%m_%Hh%M"),
        )

    interactive = not args.no_interactive

    # Initialisé ici pour être accessible dans le finally même si le try lève
    ma_client = MapAnythingClient(server_python=args.mapanything_python) \
        if args.mapanything else None

    # ── Connexion SSH ─────────────────────────────────────────────────────────
    pw_file = os.path.join(_ROOT, "tiago_commandes", "password.txt")
    password = None
    if os.path.exists(pw_file):
        with open(pw_file) as f:
            password = f.read().strip()
    if not password:
        password = getpass.getpass(f"Password for {args.user}@{args.host}: ")

    print(f"\nConnexion SSH → {args.user}@{args.host}…")
    client = TiagoClient(hostname=args.host, username=args.user, password=password)
    if not client.connect():
        sys.exit(1)
    print("Connecté.")

    try:
        # ── Paramètres ────────────────────────────────────────────────────────
        params_name  = os.path.join(_ROOT, "configs", "macarons", "macarons_default_training_config.json")
        weights_path = os.path.join(_WEIGHTS_DIR, "trained_macarons.pth")

        config_path = args.config if os.path.isabs(args.config) else os.path.join(_ROOT, args.config)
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
        params.beam_width           = test_config.get('beam_width', 10)
        params.beam_steps           = test_config.get('beam_steps', 10)
        params.sensor_range         = test_config.get('sensor_range', params.sensor_range)
        params.memory_dir_name      = "real_memory"

        if args.mapanything:
            params.sensor_range = 60.0   # map-anything voit jusqu'à 6 m
            args.no_tsdf        = True   # TSDF dégrade avec MA (cf. P03 conclusion)
            # numGPU laissé tel quel : MAGICIAN garde le GPU, map-anything fait le swap CPU↔GPU à chaque frame

        if args.n_poses is not None:
            params.n_poses_in_trajectory = args.n_poses

        # ── Device + modèle ───────────────────────────────────────────────────
        device = setup_device(params, None)
        print(f"\nDevice : {device}")

        print("\nChargement du modèle MAGICIAN…")
        _, macarons, _ = setup_test(params, weights_path, device)

        # ── Scène tiago_room ──────────────────────────────────────────────────
        print("\nChargement de la scène tiago_room…")
        scene_data         = load_tiago_room_scene(params, device)
        settings           = scene_data['settings']
        occupied_pose_data = scene_data['occupied_pose_data']

        start_cam_idx = (
            args.start_cam_idx
            if args.start_cam_idx is not None
            else settings.camera.start_positions[0]
        )
        print(f"Start cam idx : {start_cam_idx}")

        test_resolution = test_config.get('test_resolution', 0.05)
        gc.collect()
        torch.cuda.empty_cache()

        gt_scene, covered_scene, surface_scene, proxy_scene = setup_tiago_room_scenes(
            params, settings, device, test_resolution=test_resolution,
        )

        # ── Camera ────────────────────────────────────────────────────────────
        frames_path = os.path.join(args.output_dir, "frames_cache")
        camera = setup_tiago_camera(
            params, settings, occupied_pose_data,
            start_cam_idx, device, frames_path,
        )
        print(f"Camera pos: {camera.X_cam_history[0]}, view: {camera.V_cam_history[0]}")

        # ── TSDF ──────────────────────────────────────────────────────────────
        tsdf = None
        if not args.no_tsdf:
            tsdf = TSDFFusion(
                x_min      = settings.scene.x_min,
                x_max      = settings.scene.x_max,
                voxel_size = test_resolution,
                use_gpu    = False,
            )
            print(f"TSDFFusion initialisé (GPU={tsdf.use_gpu}, voxel={tsdf.voxel_size} m)")

        # ── Bridge + capture (robot réel) ─────────────────────────────────────
        bridge      = MagicianTiagoBridge(client)
        _raw_capture= RobotCaptureProvider(client)
        scan_log    = os.path.join(args.output_dir, "scan_log.json")
        capture_fn  = _LoggingCaptureFn(_raw_capture, scan_log)
        intrinsics  = CameraIntrinsics()
        print(f"scan_log.json : {os.path.abspath(scan_log)}")

        # ── Map-anything (optionnel) ───────────────────────────────────────────
        if args.mapanything:
            ma_tmp_dir = os.path.join(args.output_dir, "mapanything_depths")
            ma_client.start()
            capture_fn = MapAnythingCaptureFnWrapper(capture_fn, ma_client, ma_tmp_dir)
            print(f"[MapAnything] Actif — depths → {ma_tmp_dir}")
            print(f"[MapAnything] sensor_range=60 (6m), TSDF désactivé")

        print(f"\nOutput dir : {os.path.abspath(args.output_dir)}")
        print(f"n_poses    : {params.n_poses_in_trajectory}")
        if interactive:
            print("Mode interactif : confirmation avant chaque pose ([ENTRÉE]/[s]/[q])")
        else:
            print("Mode autonome : pas de confirmation (--no_interactive)")

        # ── IMPORTANT : recaler AMCL avant de démarrer ────────────────────────
        print("\n" + "!"*60)
        print("RAPPEL : si le robot vient d'être redémarré, recaler AMCL d'abord :")
        print("  python tiago_integration/room_scan_manual.py")
        print("  Scan> pose 0 0 0")
        print("!"*60)
        input("\nAppuyer sur ENTRÉE pour lancer la boucle MAGICIAN… ")

        # ── Boucle de trajectoire ─────────────────────────────────────────────
        print("\n" + "="*60)
        print("MAGICIAN — boucle autonome sur TIAGo")
        print("="*60 + "\n")

        live_viewer = None
        if args.view:
            if tsdf is None:
                print("[LiveView] --view ignoré : TSDF désactivé (--no_tsdf).")
            else:
                from tiago_integration.live_viewer import LiveViewer
                live_viewer = LiveViewer()
                print("[LiveView] Fenêtre ouverte — se met à jour après chaque capture.")

        imagined_gaussians_dir = os.path.join(args.output_dir, "imagined_gaussians")

        with torch.no_grad():
            results = compute_magician_trajectory_tiago(
                params, macarons, camera,
                gt_scene, surface_scene, proxy_scene, covered_scene,
                mesh=None, intersector=None,
                device=device, settings=settings,
                test_resolution        = test_resolution,
                use_perfect_depth_map  = False,
                compute_collision      = False,
                tsdf                   = tsdf,
                bridge                 = bridge,
                capture_fn             = capture_fn,
                camera_intrinsics      = intrinsics,
                output_dir             = args.output_dir,
                interactive            = interactive,
                live_viewer            = live_viewer,
                imagined_gaussians_dir = imagined_gaussians_dir,
                save_tsdf_every        = args.save_tsdf_every,
            )

        if live_viewer is not None:
            live_viewer.close()

        coverage_evolution, X_cam_history, V_cam_history, full_pc, _, _, run_stats = results

        # ── Rapport ───────────────────────────────────────────────────────────
        print("\n" + "="*60)
        print("MAGICIAN TERMINÉ")
        print("="*60)
        print(f"  Poses visitées   : {len(camera.X_cam_history)}")
        print(f"  Points cloud     : {full_pc.shape[0]}")
        print(f"  Couverture finale: {coverage_evolution[-1]:.3f}")

        os.makedirs(args.output_dir, exist_ok=True)

        # ── Métriques niveau 1 ────────────────────────────────────────────────

        # Étendue 3D reconstruite (bounding box du nuage de points final)
        reconstruction_bbox_m3 = None
        if full_pc.shape[0] > 0:
            try:
                mins = full_pc.min(dim=0).values.cpu()
                maxs = full_pc.max(dim=0).values.cpu()
                extents = (maxs - mins).tolist()
                reconstruction_bbox_m3 = {
                    'x_m': round(extents[0], 3),
                    'y_m': round(extents[1], 3),
                    'z_m': round(extents[2], 3),
                    'volume_m3': round(extents[0] * extents[1] * extents[2], 3),
                }
            except Exception:
                pass

        # Temps d'acquisition (premier snapshot → dernier snapshot)
        acquisition_duration_s = None
        acquisition_start      = None
        acquisition_end        = None
        entries = capture_fn._entries
        if len(entries) >= 2:
            def _ts_from_path(path):
                import re
                m = re.search(r'snapshot_(\d{8})_(\d{6})', path)
                if m:
                    return datetime.datetime.strptime(
                        m.group(1) + m.group(2), '%Y%m%d%H%M%S'
                    )
                return None
            t0 = _ts_from_path(entries[0].get('rgb_path', ''))
            t1 = _ts_from_path(entries[-1].get('rgb_path', ''))
            if t0 and t1:
                acquisition_start      = t0.isoformat()
                acquisition_end        = t1.isoformat()
                acquisition_duration_s = int((t1 - t0).total_seconds())

        # Stabilité FK (écart head_2 mesuré vs commandé)
        fk_tilt_errors = []
        for e in entries:
            cmd = e.get('commanded_tilt_rad')
            meas = (e.get('head_joints') or {}).get('head_2')
            if cmd is not None and meas is not None:
                fk_tilt_errors.append(abs(meas - cmd))
        fk_stability = None
        if fk_tilt_errors:
            fk_stability = {
                'n'           : len(fk_tilt_errors),
                'mean_err_rad': round(sum(fk_tilt_errors) / len(fk_tilt_errors), 4),
                'mean_err_deg': round(math.degrees(
                    sum(fk_tilt_errors) / len(fk_tilt_errors)
                ), 2),
                'max_err_rad' : round(max(fk_tilt_errors), 4),
                'max_err_deg' : round(math.degrees(max(fk_tilt_errors)), 2),
            }

        # Taux de succès navigation
        n_nav_total = run_stats['n_nav_success'] + run_stats['n_nav_failed']
        nav_success_rate = (
            round(run_stats['n_nav_success'] / n_nav_total, 3)
            if n_nav_total > 0 else None
        )

        summary = {
            'partial'            : False,
            # Métriques existantes
            'n_poses_visited'    : len(camera.X_cam_history),
            'n_points_cloud'     : full_pc.shape[0],
            'coverage_evolution' : coverage_evolution,
            'config'             : config_path,
            'scan_log'           : os.path.abspath(scan_log),
            'n_captures'         : len(entries),
            # Navigation
            'n_nav_success'         : run_stats['n_nav_success'],
            'n_nav_failed'          : run_stats['n_nav_failed'],
            'n_skipped_interactive' : run_stats['n_skipped_interactive'],
            'nav_success_rate'      : nav_success_rate,
            # Temps d'acquisition (premier → dernier snapshot)
            'acquisition_start'     : acquisition_start,
            'acquisition_end'       : acquisition_end,
            'acquisition_duration_s': acquisition_duration_s,
            # Timings détaillés
            'nav_time'              : run_stats['nav_time'],
            'capture_time'          : run_stats['capture_time'],
            'beam_search_time'      : run_stats['beam_search_time'],
            'total_compute_s'       : run_stats['total_compute_s'],
            # Étendue 3D reconstruite
            'reconstruction_bbox'   : reconstruction_bbox_m3,
            # Stabilité FK tête
            'fk_head_tilt_stability': fk_stability,
        }
        summary_path = os.path.join(args.output_dir, "real_run_summary.json")
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        print(f"\nRésumé sauvegardé : {summary_path}")

        # ── Post-traitement 3D automatique ────────────────────────────────────
        _auto_generate_3d(scan_log, args.output_dir)

    finally:
        if ma_client is not None:
            ma_client.stop()
        print("\nFermeture connexion SSH…")
        client.disconnect()


if __name__ == '__main__':
    main()
