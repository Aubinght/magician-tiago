"""
Variante TIAGo de compute_magician_trajectory.

Ce module remplace la fonction originale (macarons/testers/magician_planning.py)
par une version instrumentée pour le déploiement réel sur TIAGo.  Le code
MAGICIAN original n'est jamais modifié.

─────────────────────────────────────────────────────────────────────────────
DIFFÉRENCES VS compute_magician_trajectory
─────────────────────────────────────────────────────────────────────────────

Maillon 4 — capture réelle (NOUVEAU)
    Quand bridge et capture_fn sont fournis, la boucle appelle capture_fn()
    après chaque navigation pour obtenir RGB-D + pose depuis TIAGo.
    La frame est convertie en .pt via integrate_capture() et chargée comme
    current_frame à l'itération suivante.
    En mode simulation (bridge=None ou capture_fn=None), process_simulation_frame()
    lit les frames de synthèse depuis le disque, exactement comme l'original.

Maillon 5 — reconstruction TSDF (existant)
    Quand tsdf est fourni, fill_surface_scene est alimenté par
    tsdf.extract_point_cloud() au lieu de voxel_deduplicate(full_pc).

Refactoring interne
    process_current_frame() est décomposé en :
    - _process_frame()            : traitement commun depth → point cloud
    - process_simulation_frame()  : charge la frame de synthèse (camera.n_frames_captured)
    - process_real_frame()        : charge un .pt capturé sur le robot

─────────────────────────────────────────────────────────────────────────────
ARCHITECTURE DE LA BOUCLE (mode réel)
─────────────────────────────────────────────────────────────────────────────

    # Avant la boucle
    result₀ = capture_fn(None)               ← capture à la position initiale
    pt_path = integrate_capture(result₀, …)  ← TSDF + .pt

    # Itération pose_i
    frame_data = process_real_frame(pt_path)  ← charge le .pt courant
    … mise à jour scène MAGICIAN …
    … beam search → next_pose …
    ok = bridge.execute_goal(next_pose)       ← navigation
    if ok:
        camera.update_camera(next_idx)
        result = capture_fn(bridge.last_goal.head_tilt_rad)
        pt_path = integrate_capture(result, …)  ← prête pour pose_i+1

─────────────────────────────────────────────────────────────────────────────
USAGE
─────────────────────────────────────────────────────────────────────────────

    from tiago_integration import compute_magician_trajectory_tiago
    from tiago_integration.capture_provider import (
        RobotCaptureProvider, CameraIntrinsics,
    )
    from tiago_integration.testing import FakeNavigationBridge
    from tiago_integration.tsdf_fusion import TSDFFusion

    # Production
    bridge     = MagicianTiagoBridge(client)
    capture_fn = RobotCaptureProvider(client)
    tsdf       = TSDFFusion(x_min=settings.scene.x_min, x_max=settings.scene.x_max)

    # Dry run
    bridge     = FakeNavigationBridge()
    capture_fn = ScanLogCaptureProvider('output_scan/…/scan_log.json')
    tsdf       = TSDFFusion(…)

    results = compute_magician_trajectory_tiago(
        params, macarons, camera, gt_scene, surface_scene,
        proxy_scene, covered_scene, mesh=None, intersector=None,
        device=device, settings=settings,
        tsdf=tsdf, bridge=bridge, capture_fn=capture_fn,
        camera_intrinsics=CameraIntrinsics(),
        output_dir='output_tiago_planning',
    )
"""

from __future__ import annotations

import json
import os
import sys
from typing import TYPE_CHECKING, Optional

# Rendre la racine du repo importable quand ce fichier est exécuté seul.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import math
import sys
import time
import torch
from macarons.utility.macarons_utils import *          # fill_surface_scene, get_camera_RT, …
from macarons.utility.magician_utils import *           # line_segment_*, …
from macarons.utility.gaussian_utils import convert_camera_from_pytorch3d_to_gs
from macarons.testers.magician_planning import (
    render_gaussian_depth,
    update_gaussian_colors_from_novelty,
    load_current_frame_perfect_depth,
    apply_perfect_depth_simple,
)
from tiago_integration.tsdf_fusion import voxel_deduplicate

if TYPE_CHECKING:
    from tiago_integration.capture_provider import CaptureFn, CameraIntrinsics
    from tiago_integration.tsdf_fusion import TSDFFusion


# =============================================================================
# Helper — export imagined gaussians
# =============================================================================

def _save_imagined_gaussians_ply(gaussian_means, novelty_values, gaussian_opacities, pose_i, output_dir):
    """Sauvegarde les imagined gaussians du step pose_i en PLY.

    Encodage double dans la couleur RGB :
      - Teinte (hue) : novelty — rouge = jamais vu, bleu = déjà observé
      - Luminosité   : opacity — brillant = matière certaine (occ~1),
                                 sombre   = matière incertaine (occ~0.5)
    Le champ 'opacity' (float) est aussi stocké pour traitement externe.
    """
    import numpy as np
    os.makedirs(output_dir, exist_ok=True)

    pts = gaussian_means.detach().cpu().numpy().astype("f4")          # (N, 3)
    nov = novelty_values.detach().cpu().numpy().astype("f4")          # (N,) in [0,1]
    opc = gaussian_opacities.squeeze().detach().cpu().numpy().astype("f4")  # (N,) in [0.5,1]
    n = len(pts)

    # Luminosité : remap opacity [0.5, 1.0] → [0.2, 1.0] pour garder les points
    # peu certains visibles mais nettement plus sombres que les certains.
    brightness = 0.2 + 0.8 * (opc - 0.5) / 0.5   # [0.2, 1.0]

    r = ((1.0 - nov) * brightness * 255).astype("u1")   # rouge si unseen
    g = (nov * (1.0 - nov) * 4 * brightness * 255).astype("u1")  # pic vert à novelty=0.5
    b = (nov * brightness * 255).astype("u1")            # bleu si seen

    dtype = [("x","f4"),("y","f4"),("z","f4"),
             ("red","u1"),("green","u1"),("blue","u1"),
             ("opacity","f4")]
    data = np.zeros(n, dtype=dtype)
    data["x"] = pts[:,0]; data["y"] = pts[:,1]; data["z"] = pts[:,2]
    data["red"] = r; data["green"] = g; data["blue"] = b
    data["opacity"] = opc

    ply_path = os.path.join(output_dir, f"step_{pose_i:04d}.ply")
    header = (
        "ply\nformat binary_little_endian 1.0\n"
        f"element vertex {n}\n"
        "property float x\nproperty float y\nproperty float z\n"
        "property uchar red\nproperty uchar green\nproperty uchar blue\n"
        "property float opacity\n"
        "end_header\n"
    )
    with open(ply_path, "wb") as f:
        f.write(header.encode("ascii"))
        f.write(data.tobytes())

    opc_mean = float(opc.mean()) if n > 0 else 0.0
    nov_unseen = int((nov < 0.5).sum())
    print(f"[ImagGauss] step {pose_i:04d} — {n} pts | opc_moy={opc_mean:.3f} | unseen={nov_unseen}/{n} → {ply_path}")


# =============================================================================
# Point d'entrée principal
# =============================================================================

def compute_magician_trajectory_tiago(
    params,
    macarons,
    camera,
    gt_scene,
    surface_scene,
    proxy_scene,
    covered_scene,
    mesh,
    intersector,
    device,
    settings,
    # ── Paramètres originaux optionnels ──────────────────────────────────────
    test_resolution: float = 0.05,
    use_perfect_depth_map: bool = False,
    compute_collision: bool = False,
    # ── Paramètres TIAGo ─────────────────────────────────────────────────────
    tsdf: Optional["TSDFFusion"] = None,
    bridge=None,
    capture_fn: Optional["CaptureFn"] = None,
    camera_intrinsics: Optional["CameraIntrinsics"] = None,
    output_dir: str = "output_tiago_planning",
    interactive: bool = True,
    live_viewer=None,
    imagined_gaussians_dir: Optional[str] = None,
    replay_pose_sequence: Optional[list] = None,
    save_tsdf_every: int = 0,
):
    """
    Remplaçant drop-in de compute_magician_trajectory adapté pour TIAGo.

    Args
    ----
    tsdf : TSDFFusion (optionnel).
        Si fourni, fill_surface_scene est alimenté par tsdf.extract_point_cloud()
        (Maillon 5) plutôt que par voxel_deduplicate(full_pc).

    bridge : MagicianTiagoBridge ou FakeNavigationBridge (optionnel).
        Si fourni, navigate le robot réel (ou simule) vers chaque pose planifiée
        (Maillon 1+2).  update_camera() n'est appelé que si la navigation réussit.
        Si None : fallback simulation (camera.capture_image(mesh)).

    capture_fn : CaptureFn (optionnel).
        Callable retournant un CaptureResult depuis la position courante du robot.
        Doit être fourni conjointement avec bridge et camera_intrinsics.
        Si None : la capture simulation (process_simulation_frame) est utilisée.
        Exemple : RobotCaptureProvider(client) ou ScanLogCaptureProvider(path).

    camera_intrinsics : CameraIntrinsics (optionnel).
        Requis si capture_fn est fourni.  Utilisé pour construire l'extrinsique
        open3d pour TSDFFusion et pour png_depth_to_pt.

    output_dir : str
        Répertoire où les fichiers .pt intermédiaires sont écrits (mode réel).
        Créé automatiquement.  Défaut : 'output_tiago_planning/'.

    interactive : bool
        Si True, affiche la prochaine pose planifiée et demande confirmation
        avant d'envoyer le robot.  [ENTRÉE] = confirmer, [s] = passer cette
        pose, [q] = arrêter la boucle.  Ignoré si bridge est None.

    Tous les autres arguments sont identiques à compute_magician_trajectory.

    Returns
    -------
    Même tuple que compute_magician_trajectory + run_stats :
        (coverage_evolution, X_cam_history, V_cam_history,
         full_pc, full_pc_colors, full_pc_idx, run_stats)
    """

    # ── Validation des arguments TIAGo ────────────────────────────────────────
    _use_real_capture = (bridge is not None) and (capture_fn is not None)
    if _use_real_capture and camera_intrinsics is None:
        raise ValueError(
            "camera_intrinsics est requis quand capture_fn est fourni.  "
            "Passer une instance CameraIntrinsics (valeurs Orbbec Astra S par défaut)."
        )

    macarons.eval()

    # ── Échelle de la scène (pour beam search et seuils) ──────────────────────
    scene_bbox_x = settings.scene.x_max[0] - settings.scene.x_min[0]
    scene_bbox_y = settings.scene.x_max[1] - settings.scene.x_min[1]
    scene_bbox_z = settings.scene.x_max[2] - settings.scene.x_min[2]
    scene_scale  = (scene_bbox_x + scene_bbox_y + scene_bbox_z) / 3.0
    print(
        f"Scene scale computed: {scene_scale:.2f} "
        f"(bbox: x={scene_bbox_x:.2f}, y={scene_bbox_y:.2f}, z={scene_bbox_z:.2f})"
    )

    # ── Accumulateurs ─────────────────────────────────────────────────────────
    full_pc         = torch.zeros(0, 3, device=device)
    full_pc_colors  = torch.zeros(0, 3, device=device)
    full_pc_idx     = torch.zeros(0, 1, device=device)
    coverage_evolution = []
    pose_i = 0
    _skipped_poses: set = set()    # indices skippés via [s] ou navigation échouée
    _failed_base_keys: set = set() # bases (X,Y,azim) inaccessibles → tous tilts exclus

    # ── Stats de run (métriques niveau 1) ────────────────────────────────────
    _t_run_start         = time.perf_counter()
    _t_nav_list: list    = []     # durée navigation par pose réussie (s)
    _t_capture_list: list= []     # durée capture (appel capture_fn) par pose réussie (s)
    _t_beam_list: list   = []     # durée beam search par itération (s)
    _n_nav_success       = 0
    _n_nav_failed        = 0
    _n_skipped_interactive = 0

    def _pose_key(idx) -> tuple:
        if hasattr(idx, 'cpu'):
            return tuple(idx.cpu().tolist())
        return tuple(idx) if hasattr(idx, '__iter__') else (idx,)

    def _base_key(pose_arr) -> tuple:
        """Clé de position de base : (X_mag, Y_mag, azim_deg) arrondie à 2 décimales.
        Même base = même (x,y,theta_robot), peu importe le head tilt."""
        return (round(float(pose_arr[0]), 2), round(float(pose_arr[1]), 2), round(float(pose_arr[4]), 2))

    # ── Fermetures partagées ──────────────────────────────────────────────────

    def _process_frame(depth, mask, error_mask, rgb, R, T):
        """
        Traitement commun depth → point cloud + distances proxy.

        Partagé par process_simulation_frame() et process_real_frame().
        """
        fov_camera = camera.get_fov_camera_from_RT(R_cam=R, T_cam=T)
        X_cam      = fov_camera.get_camera_center()

        part_pc, part_pc_features = camera.compute_partial_point_cloud(
            depth           = depth,
            mask            = (mask * error_mask).bool(),
            images          = rgb,
            fov_cameras     = fov_camera,
            gathering_factor= params.gathering_factor * 4,
            fov_range       = params.sensor_range,
        )

        fov_proxy_points, fov_proxy_mask = camera.get_points_in_fov(
            proxy_scene.proxy_points,
            return_mask = True,
            fov_camera  = None,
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

        return {
            'part_pc'          : part_pc,
            'part_pc_features' : part_pc_features,
            'fov_proxy_points' : fov_proxy_points,
            'fov_proxy_mask'   : fov_proxy_mask,
            'sgn_dists'        : sgn_dists,
            'X_cam'            : X_cam,
        }

    def process_simulation_frame():
        """Charge et traite la dernière frame de synthèse (camera.n_frames_captured)."""
        current_frame = load_current_frame_perfect_depth(camera, device)
        depth, mask, error_mask, R, T = apply_perfect_depth_simple(
            current_frame, device
        )
        return _process_frame(depth, mask, error_mask, current_frame['rgb'], R, T)

    def process_real_frame(pt_path: str):
        """
        Charge et traite un fichier .pt produit par integrate_capture().

        Le fichier .pt contient : rgb (1,H,W,3), zbuf (1,H,W,1), mask (1,H,W,1),
        R (1,3,3), T (1,3), zfar — exactement le format de camera.capture_image().
        Pour la vraie donnée, tous les pixels valides (mask=True) sont considérés
        fiables → error_mask = mask (pas de masque d'erreur GT).
        """
        import torch.nn.functional as F
        frame = torch.load(pt_path, map_location=device, weights_only=False)
        depth = frame['zbuf'].to(device)   # (1, H, W, 1)
        mask  = frame['mask'].to(device)   # (1, H, W, 1) bool
        rgb   = frame['rgb'].to(device)    # (1, H, W, 3)
        R     = frame['R'].to(device)      # (1, 3, 3)
        T     = frame['T'].to(device)      # (1, 3)

        # Artefact barre IR Orbbec Astra S — invalide y=0–127 (résolution native H=480).
        # Couvre la barre principale (variable y≈50–127) et la bande top (y=0–14).
        # → analyse complète : docs/depth_bar_artifact.md
        if depth.shape[1] == 480:
            depth[:, 0:128, :, :] = -1.0
            mask[:, 0:128, :, :] = False

        # Clip à sensor_range (configurable) : pixels au-delà invalides.
        far = depth > params.sensor_range
        depth[far] = -1.0
        mask[far]  = False

        tgt_h, tgt_w = params.image_height, params.image_width
        if depth.shape[1] != tgt_h or depth.shape[2] != tgt_w:
            # (1, H, W, C) → (1, C, H, W) → interpolate → (1, C, h, w) → (1, h, w, C)
            depth = F.interpolate(
                depth.permute(0, 3, 1, 2), size=(tgt_h, tgt_w), mode='bilinear', align_corners=False
            ).permute(0, 2, 3, 1)
            mask = F.interpolate(
                mask.float().permute(0, 3, 1, 2), size=(tgt_h, tgt_w), mode='nearest'
            ).permute(0, 2, 3, 1).bool()
            rgb = F.interpolate(
                rgb.permute(0, 3, 1, 2), size=(tgt_h, tgt_w), mode='bilinear', align_corners=False
            ).permute(0, 2, 3, 1)

        error_mask = mask.clone()
        return _process_frame(depth, mask, error_mask, rgb, R, T)

    def _find_nearest_pose_idx(x_ros: float, y_ros: float) -> int:
        """Retourne l'index MAGICIAN le plus proche de (x_ros, y_ros) en convention ZX."""
        scale = params.scene_scale_factor
        target_X = y_ros * scale   # X_mag = y_ros * 10  (convention ZX)
        target_Z = x_ros * scale   # Z_mag = x_ros * 10
        n_total = int(
            settings.camera.pose_l
            * settings.camera.pose_w
            * settings.camera.pose_h
            * settings.camera.pose_n_elev
            * settings.camera.pose_n_azim
        )
        best_idx, best_dist = 0, float('inf')
        for idx in range(n_total):
            try:
                p, _ = camera.get_pose_from_idx(idx)
                pa = p.cpu().numpy() if hasattr(p, 'cpu') else p
                d = math.sqrt((pa[0] - target_X) ** 2 + (pa[2] - target_Z) ** 2)
                if d < best_dist:
                    best_dist = d
                    best_idx = idx
            except Exception:
                continue
        print(f"[MANUAL] Pose MAGICIAN la plus proche : idx={best_idx}  (dist {best_dist:.2f} u.)")
        return torch.tensor(best_idx, device=device, dtype=torch.long)

    # ── Capture initiale (mode réel) ──────────────────────────────────────────
    #
    # On capture à la position de départ avant d'entrer dans la boucle.
    # head_tilt_rad=None : pas de gate de stabilisation (position inconnue).

    _current_pt: Optional[str] = None

    if _use_real_capture:
        from tiago_integration.frame_integration import integrate_capture
        print("[Maillon4] Capture initiale à la position de départ…")
        result0 = capture_fn(head_tilt_rad=None)
        if result0 is None:
            raise RuntimeError(
                "[Maillon4] La capture initiale a échoué.  "
                "Vérifier la connexion SSH et les topics ROS."
            )
        _current_pt = integrate_capture(
            result          = result0,
            intrinsics      = camera_intrinsics,
            tsdf            = tsdf,
            zfar            = camera.zfar,
            output_dir      = output_dir,
            frame_idx       = 0,
            device          = device,
            scene_scale_factor = params.scene_scale_factor,
        )
        print(f"[Maillon4] Frame initiale sauvegardée : {_current_pt}")
        if live_viewer is not None and tsdf is not None:
            live_viewer.update(tsdf, "pose initiale")

    # ── Sauvegarde incrémentale du summary (anti-crash) ──────────────────────

    def _save_partial_summary() -> None:
        """Écrase real_run_summary.json après chaque pose — protection anti-crash."""
        if not output_dir or not _use_real_capture:
            return

        def _s(lst):
            if not lst:
                return {'n': 0, 'mean_s': None, 'min_s': None, 'max_s': None, 'total_s': None}
            return {
                'n': len(lst), 'mean_s': round(sum(lst) / len(lst), 2),
                'min_s': round(min(lst), 2), 'max_s': round(max(lst), 2),
                'total_s': round(sum(lst), 2),
            }

        n_nav_total = _n_nav_success + _n_nav_failed
        data = {
            'partial'               : True,
            'pose_i'                : pose_i,
            'n_poses_visited'       : len(camera.X_cam_history),
            'n_points_cloud'        : int(full_pc.shape[0]),
            'coverage_evolution'    : coverage_evolution[:],
            'n_nav_success'         : _n_nav_success,
            'n_nav_failed'          : _n_nav_failed,
            'n_skipped_interactive' : _n_skipped_interactive,
            'nav_success_rate'      : round(_n_nav_success / n_nav_total, 3) if n_nav_total > 0 else None,
            'nav_time'              : _s(_t_nav_list),
            'capture_time'          : _s(_t_capture_list),
            'beam_search_time'      : _s(_t_beam_list),
            'total_compute_s'       : round(time.perf_counter() - _t_run_start, 1),
            'n_captures'            : len(getattr(capture_fn, '_entries', [])),
            # Poses exclues de la navigation
            'skipped_poses'         : [list(k) for k in _skipped_poses],
            'failed_base_keys'      : [list(k) for k in _failed_base_keys],
        }
        _spath = os.path.join(output_dir, "real_run_summary.json")
        os.makedirs(output_dir, exist_ok=True)
        with open(_spath, 'w') as _f:
            json.dump(data, _f, indent=2)

    # ── Log des décisions beam search (incrémental) ───────────────────────────

    _decisions: list = []

    def _save_decisions_log() -> None:
        """Écrase decisions_log.json après chaque step — log incrémental anti-crash."""
        if not output_dir or not _decisions:
            return
        _dpath = os.path.join(output_dir, "decisions_log.json")
        os.makedirs(output_dir, exist_ok=True)
        with open(_dpath, 'w') as _f:
            json.dump(_decisions, _f, indent=2)

    def _make_decision_entry(
        step: int,
        n_gaussians: int,
        n_unseen: int,
        n_candidates: int,
        beam_steps_done: int,
        next_idx,
        next_pose,
        chosen_score,
        t_beam_s,
    ) -> dict:
        """Construit une entrée decisions_log pour un step donné."""
        entry = {
            'step'            : step,
            'n_gaussians'     : n_gaussians,
            'n_unseen'        : n_unseen,
            'n_beam_candidates': n_candidates,
            'beam_steps_done' : beam_steps_done,
            'chosen_score'    : round(chosen_score, 4) if chosen_score is not None else None,
            't_beam_s'        : round(t_beam_s, 2) if t_beam_s is not None else None,
            'nav_result'      : None,    # rempli après navigation
        }
        # Index et pose MAGICIAN
        if next_idx is not None:
            try:
                entry['chosen_pose_idx'] = next_idx.cpu().tolist() if hasattr(next_idx, 'cpu') else list(next_idx)
            except Exception:
                entry['chosen_pose_idx'] = None
        else:
            entry['chosen_pose_idx'] = None

        if next_pose is not None:
            try:
                pose_list = next_pose.cpu().tolist() if hasattr(next_pose, 'cpu') else list(next_pose)
                entry['chosen_pose_magician'] = [round(v, 3) for v in pose_list]
            except Exception:
                entry['chosen_pose_magician'] = None
            # Conversion ROS
            try:
                from tiago_commandes.magician_bridge import magician_goal_to_tiago as _m2t
                goal = _m2t(tuple(next_pose.cpu().numpy()))
                entry['chosen_pose_ros'] = {
                    'x_m'      : round(goal.x_ros, 3),
                    'y_m'      : round(goal.y_ros, 3),
                    'theta_deg': round(math.degrees(goal.theta_ros), 1),
                    'tilt_deg' : round(math.degrees(goal.head_tilt_rad), 1),
                }
            except Exception:
                pass
        else:
            entry['chosen_pose_magician'] = None

        return entry

    # ── Boucle principale ─────────────────────────────────────────────────────

    while pose_i <= params.n_poses_in_trajectory:
        if pose_i % 10 == 0:
            print("Processing pose", str(pose_i) + "...")

        camera.fov_camera_0 = camera.fov_camera

        # ── Recompute surface ──────────────────────────────────────────────────
        if pose_i > 0 and pose_i % params.recompute_surface_every_n_loop == 0:
            if tsdf is not None:
                print("Recomputing surface from TSDF…")
                tsdf_pts     = tsdf.extract_point_cloud()                 # (N,3) mètres
                tsdf_pts     = tsdf_pts.to(device)
                surface_pts  = tsdf_pts * params.scene_scale_factor       # → unités MAGICIAN
            else:
                print("Recomputing surface (voxel-deduplicated)…")
                surface_pts  = voxel_deduplicate(full_pc, voxel_size=test_resolution)

            fill_surface_scene(
                surface_scene,
                surface_pts,
                random_sampling_max_size        = params.n_gt_surface_points,
                min_n_points_per_cell_fill      = 3,
                progressive_fill                = params.progressive_fill,
                max_n_points_per_fill           = params.max_points_per_progressive_fill,
            )

        # ── Traitement de la frame courante ────────────────────────────────────
        if _use_real_capture:
            frame_data = process_real_frame(_current_pt)
        else:
            frame_data = process_simulation_frame()

        # ── Mise à jour de la scène MAGICIAN ──────────────────────────────────
        part_pc_features = torch.zeros(
            len(frame_data['part_pc']), 1, device=device
        )
        covered_scene.fill_cells(frame_data['part_pc'], features=part_pc_features)
        surface_scene.fill_cells(frame_data['part_pc'], features=part_pc_features)
        full_pc       = torch.vstack((full_pc,      frame_data['part_pc']))
        full_pc_colors= torch.vstack((full_pc_colors, frame_data['part_pc_features']))
        part_pc_idx   = torch.full(
            (frame_data['part_pc'].shape[0], 1), pose_i, device=device
        )
        full_pc_idx = torch.vstack((full_pc_idx, part_pc_idx))

        if frame_data['fov_proxy_mask'].any():
            fov_proxy_indices = proxy_scene.get_proxy_indices_from_mask(
                frame_data['fov_proxy_mask']
            )
            proxy_scene.fill_cells(
                frame_data['fov_proxy_points'],
                features=fov_proxy_indices.view(-1, 1),
            )
            proxy_scene.update_proxy_view_states(
                camera,
                frame_data['fov_proxy_mask'],
                signed_distances    = frame_data['sgn_dists'],
                distance_to_surface = None,
                X_cam               = frame_data['X_cam'],
            )
            proxy_scene.update_proxy_supervision_occ(
                frame_data['fov_proxy_mask'],
                frame_data['sgn_dists'],
                tol=params.carving_tolerance,
            )
            proxy_scene.update_proxy_out_of_field(frame_data['fov_proxy_mask'])

        surface_scene.set_all_features_to_value(value=1.)

        # ── Couverture ────────────────────────────────────────────────────────
        #
        # En déploiement réel gt_scene est vide (pas de mesh GT).
        # Quand n_gt_pts == 0, proxy métrique = fraction poses visitées / total.
        try:
            current_coverage = gt_scene.scene_coverage(
                covered_scene,
                surface_epsilon=2 * test_resolution * params.scene_scale_factor,
            )
        except ZeroDivisionError:
            current_coverage = (0.0, 0)
        _, n_gt_pts = current_coverage
        if n_gt_pts > 0:
            current_cov = current_coverage[0].item() if current_coverage[0] != 0. else 0.
        elif tsdf is not None:
            n_visited   = len(camera.X_cam_history)
            total_poses = (
                settings.camera.pose_l
                * settings.camera.pose_w
                * settings.camera.pose_h
            )
            current_cov = min(1.0, n_visited / max(total_poses, 1))
        else:
            current_cov = 0.0

        if pose_i % 5 == 0:
            print("==========current coverage:", current_cov)
        coverage_evolution.append(current_cov / settings.scene.visibility_ratio)

        # ── Champ de probabilité d'occupation ────────────────────────────────
        with torch.no_grad():
            X_world, view_harmonics, occ_probs = compute_scene_occupancy_probability_field(
                params, macarons.scone, camera, surface_scene, proxy_scene, device,
            )
        filtered_X_world = X_world[occ_probs.squeeze() > 0.5]
        n_points         = filtered_X_world.shape[0]
        gaussian_means   = filtered_X_world

        occ_values        = occ_probs[occ_probs.squeeze() > 0.5]
        gaussian_opacities= occ_values
        gaussian_scales   = torch.ones(n_points, 3, device=device) * (0.7154 / 2)
        gaussian_rotations= torch.tensor(
            [[1, 0, 0, 0]], device=device, dtype=torch.float32
        ).repeat(n_points, 1)

        # ── Matrice K (initialisée une seule fois) ────────────────────────────
        if pose_i == 0:
            sample_X_cam = camera.X_cam_history[0].view(1, 3)
            sample_V_cam = camera.V_cam_history[0].view(1, 2)
            R_sample, T_sample = get_camera_RT(sample_X_cam, sample_V_cam)
            sample_camera = FoVPerspectiveCameras(
                R=R_sample, T=T_sample, zfar=camera.zfar, device=device,
            )
            K_matrix = (
                sample_camera.get_projection_transform()
                .get_matrix()
                .transpose(-1, -2)
            )

        # ── Novelty historique ────────────────────────────────────────────────
        novelty_values = torch.zeros(n_points, device=device)
        history_length = len(camera.X_cam_history)

        for cam_idx in range(history_length):
            current_X_cam = camera.X_cam_history[cam_idx]
            current_V_cam = camera.V_cam_history[cam_idx]
            R_cam, T_cam  = get_camera_RT(
                current_X_cam.view(1, 3), current_V_cam.view(1, 2)
            )
            current_fov_camera = FoVPerspectiveCameras(
                R=R_cam, T=T_cam, zfar=camera.zfar, device=device,
            )
            current_fov_camera.K = K_matrix

            gs_cameras  = convert_camera_from_pytorch3d_to_gs(
                current_fov_camera,
                height=camera.image_height,
                width =camera.image_width,
                device=device,
            )
            gs_camera = gs_cameras[0]

            with torch.no_grad():
                rendered_depth, _ = render_gaussian_depth(
                    gaussian_means     = gaussian_means,
                    gaussian_opacities = gaussian_opacities,
                    gaussian_scales    = gaussian_scales,
                    gaussian_rotations = gaussian_rotations,
                    gaussian_colors    = update_gaussian_colors_from_novelty(novelty_values),
                    gs_camera          = gs_camera,
                    device             = device,
                    bg_color           = torch.tensor([1., 1., 1.], device=device),
                    kernel_size        = 0.01,
                )
                current_depth_map    = rendered_depth[0]
                current_visible_mask = camera.check_point_visibility_from_depth(
                    filtered_X_world, current_fov_camera, current_depth_map,
                    depth_tolerance=1.0,
                )
                novelty_values[current_visible_mask] = 1.0

        print(f"historical: {novelty_values.sum().item()}/{n_points}")

        if imagined_gaussians_dir is not None:
            _save_imagined_gaussians_ply(
                gaussian_means, novelty_values, gaussian_opacities,
                pose_i, imagined_gaussians_dir,
            )

        # ── Mode replay : court-circuit le beam search ────────────────────────
        if replay_pose_sequence is not None:
            if pose_i >= len(replay_pose_sequence):
                print(f"[Replay] Séquence épuisée à la pose {pose_i}. Fin.")
                pose_i += 1
                break
            _replay_idx  = torch.tensor(replay_pose_sequence[pose_i], device=device, dtype=torch.long)
            next_idx     = _replay_idx
            next_pose, _ = camera.get_pose_from_idx(next_idx)
            print(f"[Replay] step {pose_i:02d} → idx={replay_pose_sequence[pose_i]}")
            _t_beam_start = time.perf_counter()
            _skip_beam = True
        else:
            _t_beam_start = time.perf_counter()
            _skip_beam = False

        if not _skip_beam:
            remaining_steps  = params.n_poses_in_trajectory + 1 - history_length
            print(f"Beam search remain: {remaining_steps} steps")

        _last_beam_n_candidates = 0   # nb candidats scorés au dernier beam step
        initial_pose_idx = camera.cam_idx
        beams = [{
            'trajectory'         : [],
            'novelty_values'     : novelty_values.clone(),
            'score'              : novelty_values.sum().item(),
            'total_coverage_gain': 0.0,
            'current_pose_idx'   : initial_pose_idx,
        }]

        beam_width = params.beam_width
        _beam_log = []
        if not _skip_beam:
            for bs_i in range(params.beam_steps):
                print(f"Beam search step {bs_i + 1}/{params.beam_steps}")
                all_candidates = []
                _bs_log = {
                    'bs_i'                 : bs_i,
                    'n_rejected_self'      : 0,
                    'n_rejected_skipped'   : 0,
                    'n_rejected_failed_nav': 0,
                    'n_rejected_collision' : 0,
                    'candidates'           : [],
                }

                for beam in beams:
                    neighbor_indices = camera.get_neighboring_poses(
                        pose_idx=beam['current_pose_idx'],
                    )
                    valid_neighbors  = camera.get_valid_neighbors(
                        neighbor_indices=neighbor_indices, mesh=mesh,
                    )

                    rendering_candidate = []
                    idx_candidate       = []

                    current_pose, _ = camera.get_pose_from_idx(beam['current_pose_idx'])
                    X_current, _, _ = camera.get_camera_parameters_from_pose(current_pose)
                    current_loc     = X_current[0].cpu().numpy()

                    for row in valid_neighbors:
                        if torch.equal(row, beam['current_pose_idx']):
                            _bs_log['n_rejected_self'] += 1
                            continue  # boundary clamping can produce self as neighbor
                        if _pose_key(row) in _skipped_poses:
                            _bs_log['n_rejected_skipped'] += 1
                            continue
                        neighbor_pose, _ = camera.get_pose_from_idx(row)
                        if _base_key(tuple(neighbor_pose.cpu().numpy())) in _failed_base_keys:
                            _bs_log['n_rejected_failed_nav'] += 1
                            continue
                        X_neighbor, V_neighbor, fov_neighbor = (
                            camera.get_camera_parameters_from_pose(neighbor_pose)
                        )
                        target_loc = X_neighbor[0].cpu().numpy()

                        if bs_i == 0:
                            # Filtrage par intersection mesh (ou pas d'intersector
                            # en déploiement réel — on autorise toutes les poses,
                            # MoveBase gère les obstacles physiques).
                            if intersector is not None and line_segment_mesh_intersection(
                                current_loc, target_loc, intersector
                            ):
                                _bs_log['n_rejected_collision'] += 1
                                continue
                        else:
                            if line_segment_intersects_point_cloud_region(
                                filtered_X_world, X_current[0], X_neighbor[0],
                            ):
                                _bs_log['n_rejected_collision'] += 1
                                continue

                        rendering_candidate.append(fov_neighbor)
                        idx_candidate.append(row)

                    if not rendering_candidate:
                        continue

                    for j, pose_idx in enumerate(idx_candidate):
                        fov_camera        = rendering_candidate[j]
                        fov_camera.K      = K_matrix
                        current_novelty   = beam['novelty_values']
                        gaussian_colors   = update_gaussian_colors_from_novelty(current_novelty)

                        gs_cameras = convert_camera_from_pytorch3d_to_gs(
                            fov_camera,
                            height=camera.image_height,
                            width =camera.image_width,
                            device=device,
                        )
                        gs_camera = gs_cameras[0]

                        with torch.no_grad():
                            rendered_depth, rendered_image = render_gaussian_depth(
                                gaussian_means     = gaussian_means,
                                gaussian_opacities = gaussian_opacities,
                                gaussian_scales    = gaussian_scales,
                                gaussian_rotations = gaussian_rotations,
                                gaussian_colors    = gaussian_colors,
                                gs_camera          = gs_camera,
                                device             = device,
                                bg_color           = torch.tensor([1., 1., 1.], device=device),
                                kernel_size        = 0.01,
                            )
                            depth_map         = rendered_depth[0]
                            visible_mask      = camera.check_point_visibility_from_depth(
                                filtered_X_world, fov_camera, depth_map, depth_tolerance=1.0,
                            )
                            valid_depth_mask  = depth_map > 0
                            grayscale         = rendered_image.mean(dim=0)
                            depth_threshold   = scene_scale / 2.0

                            if valid_depth_mask.any():
                                nb_obs_per_pixel = (depth_map / depth_threshold) ** 2
                                depth_weight     = nb_obs_per_pixel.clamp_max(1.0)
                                coverage_gain    = (
                                    grayscale * depth_weight * valid_depth_mask.float()
                                ).sum().item()
                            else:
                                coverage_gain = 0.0

                            new_novelty = current_novelty.clone()
                            new_novelty[visible_mask] = 1.0

                            try:
                                _cand_pose, _ = camera.get_pose_from_idx(pose_idx)
                                _cand_pose_list = [round(v, 3) for v in _cand_pose.cpu().tolist()]
                                try:
                                    from tiago_commandes.magician_bridge import magician_goal_to_tiago as _m2t_bs
                                    _cg = _m2t_bs(tuple(_cand_pose.cpu().numpy()))
                                    _cand_ros = {
                                        'x_m'      : round(_cg.x_ros, 3),
                                        'y_m'      : round(_cg.y_ros, 3),
                                        'theta_deg': round(math.degrees(_cg.theta_ros), 1),
                                        'tilt_deg' : round(math.degrees(_cg.head_tilt_rad), 1),
                                    }
                                except Exception:
                                    _cand_ros = None
                            except Exception:
                                _cand_pose_list = None
                                _cand_ros = None
                            _bs_log['candidates'].append({
                                'pose_idx'            : pose_idx.cpu().tolist() if hasattr(pose_idx, 'cpu') else list(pose_idx),
                                'pose_magician'       : _cand_pose_list,
                                'pose_ros'            : _cand_ros,
                                'coverage_gain'       : round(coverage_gain, 4),
                                'total_coverage_gain' : round(beam['total_coverage_gain'] + coverage_gain, 4),
                            })

                            all_candidates.append({
                                'trajectory'          : beam['trajectory'] + [pose_idx],
                                'novelty_values'      : new_novelty,
                                'coverage_gain'       : coverage_gain,
                                'total_coverage_gain' : beam['total_coverage_gain'] + coverage_gain,
                                'current_pose_idx'    : pose_idx,
                            })

                if not all_candidates:
                    print("No valid candidates found!")
                    break

                all_candidates.sort(key=lambda x: x['total_coverage_gain'], reverse=True)
                beams = all_candidates[:beam_width]
                _last_beam_n_candidates = len(all_candidates)
                _beam_log.append(_bs_log)
                print(
                    f"Top {min(beam_width, len(all_candidates))} beams "
                    f"from {len(all_candidates)} candidates"
                )

            _t_beam_list.append(time.perf_counter() - _t_beam_start)

            if not beams:
                print("No valid trajectory found!")
                _no_traj_break = True
            else:
                best_trajectory = beams[0]['trajectory']
                _no_traj_break  = not best_trajectory
                if _no_traj_break:
                    print("No valid trajectory found — toutes les poses accessibles sont épuisées.")
        else:
            # Mode replay : next_idx déjà fixé, pas de beam search
            best_trajectory = [next_idx]
            _no_traj_break  = False

        if _no_traj_break:
            if not (interactive and bridge is not None):
                break
            # ── Prompt manuel d'urgence ────────────────────────────────────────
            print("\n" + "="*60)
            print("MAGICIAN n'a plus de poses accessibles depuis la position courante.")
            print("Vous pouvez naviguer manuellement vers une nouvelle zone.")
            print("="*60)
            _exhausted_result = 'quit'
            while True:
                raw_ex = input("  [g X Y θ] goto manuel  [q] quitter : ").strip()
                cmd_ex = raw_ex.lower()
                if cmd_ex == 'q':
                    break
                elif cmd_ex.startswith('g ') or cmd_ex == 'g':
                    parts_ex = raw_ex.split()
                    if len(parts_ex) < 3:
                        print("  Usage: g <x_ros> <y_ros> [theta_deg]")
                        continue
                    try:
                        gx_ex     = float(parts_ex[1])
                        gy_ex     = float(parts_ex[2])
                        gtheta_ex = float(parts_ex[3]) if len(parts_ex) > 3 else 0.0
                    except ValueError:
                        print("  Valeurs invalides — x, y, theta doivent être des nombres.")
                        continue
                    try:
                        from magician_bridge import navigate_to as _nav_to_ex
                    except ImportError:
                        from tiago_commandes.magician_bridge import navigate_to as _nav_to_ex
                    _gtheta_rad_ex = math.radians(gtheta_ex)
                    print(f"\n[MANUAL] Navigation → x={gx_ex:.2f} m  y={gy_ex:.2f} m  θ={gtheta_ex:.1f}°")
                    _t_gnav_ex = time.perf_counter()
                    _gnav_ok_ex = _nav_to_ex(bridge.client, gx_ex, gy_ex, _gtheta_rad_ex)
                    if not _gnav_ok_ex:
                        _n_nav_failed += 1
                        print("[MANUAL] Navigation échouée. Essayer une autre position.")
                        continue
                    _n_nav_success += 1
                    _t_nav_list.append(time.perf_counter() - _t_gnav_ex)
                    if _use_real_capture:
                        _t_gcap_ex = time.perf_counter()
                        _gresult_ex = capture_fn(head_tilt_rad=None)
                        _t_capture_list.append(time.perf_counter() - _t_gcap_ex)
                        if _gresult_ex is not None:
                            from tiago_integration.frame_integration import integrate_capture
                            _current_pt = integrate_capture(
                                result             = _gresult_ex,
                                intrinsics         = camera_intrinsics,
                                tsdf               = tsdf,
                                zfar               = camera.zfar,
                                output_dir         = output_dir,
                                frame_idx          = pose_i + 1,
                                device             = device,
                                scene_scale_factor = params.scene_scale_factor,
                            )
                            print(f"[MANUAL] Frame sauvegardée : {_current_pt}")
                            if live_viewer is not None and tsdf is not None:
                                live_viewer.update(tsdf, f"manual {pose_i+1}")
                        else:
                            print("[MANUAL] Capture échouée — frame précédente réutilisée.")
                    _manual_idx_ex = _find_nearest_pose_idx(gx_ex, gy_ex)
                    camera.update_camera(_manual_idx_ex)
                    print(f"[MANUAL] Pose idx={_manual_idx_ex} marquée visitée.")
                    _exhausted_result = 'manual'
                    break
                else:
                    print("  Commande inconnue. Tapez 'g X Y theta' ou 'q'.")
            if _exhausted_result == 'quit':
                break
            # Manual goto réussi → on repart pour un nouveau beam search depuis la nouvelle position
            pose_i += 1
            _save_partial_summary()
            continue

        next_idx        = best_trajectory[0]
        next_pose, _    = camera.get_pose_from_idx(next_idx)
        print(f"move one step: pose_idx = {next_idx}")

        _decision = _make_decision_entry(
            step             = pose_i,
            n_gaussians      = n_points,
            n_unseen         = int((novelty_values < 0.5).sum()),
            n_candidates     = _last_beam_n_candidates,
            beam_steps_done  = params.beam_steps if not _skip_beam else 0,
            next_idx         = next_idx,
            next_pose        = next_pose,
            chosen_score     = beams[0]['total_coverage_gain'] if beams else None,
            t_beam_s         = _t_beam_list[-1] if _t_beam_list else None,
        )
        _decision['beam_detail'] = _beam_log

        # ── Navigation + capture ──────────────────────────────────────────────
        if bridge is not None:
            # ── Mode interactif : confirmation avant d'envoyer le robot ──────
            if interactive:
                pose_arr = tuple(next_pose.cpu().numpy())
                print(f"\n{'='*60}")
                print(f"[MAGICIAN] Prochaine pose : idx={next_idx}")
                print(f"  MAGICIAN : {[f'{v:.3f}' for v in pose_arr]}")
                try:
                    from tiago_commandes.magician_bridge import magician_goal_to_tiago
                    goal = magician_goal_to_tiago(pose_arr)
                    print(
                        f"  ROS      : x={goal.x_ros:.2f} m  y={goal.y_ros:.2f} m  "
                        f"θ={math.degrees(goal.theta_ros):.0f}°  "
                        f"tilt={math.degrees(goal.head_tilt_rad):.0f}°"
                    )
                except Exception:
                    pass
                print(f"{'='*60}")
                _interactive_result = 'confirm'
                while True:
                    raw = input(
                        "  [ENTRÉE] confirmer  [s] passer  [v] voir nuage"
                        "  [g X Y θ] goto manuel  [q] quitter : "
                    ).strip()
                    cmd = raw.lower()
                    if cmd == 'q':
                        _interactive_result = 'quit'
                        print("[MAGICIAN] Arrêt demandé par l'utilisateur.")
                        break
                    elif cmd == 's':
                        _skipped_poses.add(_pose_key(next_idx))
                        _n_skipped_interactive += 1
                        print(f"[MAGICIAN] Pose {next_idx} passée (exclue pour ce run).")
                        _decision['nav_result'] = 'skipped_interactive'
                        _decisions.append(_decision)
                        _save_decisions_log()
                        pose_i += 1
                        _save_partial_summary()
                        _interactive_result = 'skip'
                        break
                    elif cmd == 'v':
                        if tsdf is not None:
                            try:
                                import open3d as o3d
                                import numpy as np
                                pts_tensor = tsdf.extract_point_cloud()
                                pts_np = pts_tensor.cpu().numpy() if hasattr(pts_tensor, 'cpu') else np.asarray(pts_tensor)
                                pcd = o3d.geometry.PointCloud()
                                pcd.points = o3d.utility.Vector3dVector(pts_np[:, :3])
                                print("[View] Fermer la fenêtre pour continuer…")
                                o3d.visualization.draw_geometries(
                                    [pcd],
                                    window_name=f"TSDF — pose {pose_i}",
                                )
                            except Exception as e:
                                print(f"[View] Erreur Open3D : {e}")
                        else:
                            print("[View] TSDF non disponible (--no_tsdf).")
                        continue
                    elif cmd.startswith('g ') or cmd == 'g':
                        parts = raw.split()
                        if len(parts) < 3:
                            print("  Usage: g <x_ros> <y_ros> [theta_deg]")
                            continue
                        try:
                            gx     = float(parts[1])
                            gy     = float(parts[2])
                            gtheta = float(parts[3]) if len(parts) > 3 else 0.0
                        except ValueError:
                            print("  Valeurs invalides — x, y, theta doivent être des nombres.")
                            continue
                        try:
                            from magician_bridge import navigate_to as _nav_to
                        except ImportError:
                            from tiago_commandes.magician_bridge import navigate_to as _nav_to
                        _gtheta_rad = math.radians(gtheta)
                        print(f"\n[MANUAL] Navigation → x={gx:.2f} m  y={gy:.2f} m  θ={gtheta:.1f}°")
                        _t_gnav = time.perf_counter()
                        _gnav_ok = _nav_to(bridge.client, gx, gy, _gtheta_rad)
                        if not _gnav_ok:
                            _n_nav_failed += 1
                            print("[MANUAL] Navigation échouée. Choisir une autre action.")
                            continue
                        _n_nav_success += 1
                        _t_nav_list.append(time.perf_counter() - _t_gnav)
                        if _use_real_capture:
                            _t_gcap = time.perf_counter()
                            _gresult = capture_fn(head_tilt_rad=None)
                            _t_capture_list.append(time.perf_counter() - _t_gcap)
                            if _gresult is not None:
                                from tiago_integration.frame_integration import integrate_capture
                                _current_pt = integrate_capture(
                                    result             = _gresult,
                                    intrinsics         = camera_intrinsics,
                                    tsdf               = tsdf,
                                    zfar               = camera.zfar,
                                    output_dir         = output_dir,
                                    frame_idx          = pose_i + 1,
                                    device             = device,
                                    scene_scale_factor = params.scene_scale_factor,
                                )
                                print(f"[MANUAL] Frame sauvegardée : {_current_pt}")
                                if live_viewer is not None and tsdf is not None:
                                    live_viewer.update(tsdf, f"manual {pose_i+1}")
                            else:
                                print("[MANUAL] Capture échouée — frame précédente réutilisée.")
                        _manual_idx = _find_nearest_pose_idx(gx, gy)
                        camera.update_camera(_manual_idx)
                        pose_i += 1
                        _save_partial_summary()
                        _interactive_result = 'manual'
                        break
                    else:
                        break  # ENTRÉE ou autre → confirmer
                if _interactive_result == 'quit':
                    break
                if _interactive_result in ('skip', 'manual'):
                    continue

            _t_nav_start = time.perf_counter()
            success = bridge.execute_goal(tuple(next_pose.cpu().numpy()))
            _t_nav_elapsed = time.perf_counter() - _t_nav_start

            if success:
                _n_nav_success += 1
                _t_nav_list.append(_t_nav_elapsed)
                camera.update_camera(next_idx)

                if _use_real_capture:
                    head_tilt = (
                        bridge.last_goal.head_tilt_rad
                        if bridge.last_goal is not None
                        else None
                    )
                    _t_cap_start = time.perf_counter()
                    result = capture_fn(head_tilt_rad=head_tilt)
                    _t_capture_list.append(time.perf_counter() - _t_cap_start)
                    if result is not None:
                        from tiago_integration.frame_integration import integrate_capture
                        _current_pt = integrate_capture(
                            result          = result,
                            intrinsics      = camera_intrinsics,
                            tsdf            = tsdf,
                            zfar            = camera.zfar,
                            output_dir      = output_dir,
                            frame_idx       = pose_i + 1,
                            device          = device,
                            scene_scale_factor = params.scene_scale_factor,
                        )
                        print(f"[Maillon4] Frame {pose_i+1} sauvegardée : {_current_pt}")
                        if live_viewer is not None and tsdf is not None:
                            live_viewer.update(tsdf, f"pose {pose_i+1}")
                    else:
                        print(
                            f"[Maillon4] Capture échouée à la pose {pose_i+1} — "
                            "réutilisation de la frame précédente."
                        )

                _decision['nav_result'] = 'success'
                _decisions.append(_decision)
                _save_decisions_log()

                # ── TSDF snapshot périodique ───────────────────────────────────
                if (save_tsdf_every > 0 and tsdf is not None
                        and (pose_i + 1) % save_tsdf_every == 0):
                    try:
                        import open3d as o3d
                        _tsdf_snap_dir = os.path.join(output_dir, "tsdf_snapshots")
                        os.makedirs(_tsdf_snap_dir, exist_ok=True)
                        _tsdf_pts = tsdf.extract_point_cloud()
                        _tsdf_np  = _tsdf_pts.cpu().numpy() if hasattr(_tsdf_pts, 'cpu') else _tsdf_pts
                        _pcd = o3d.geometry.PointCloud()
                        _pcd.points = o3d.utility.Vector3dVector(_tsdf_np[:, :3])
                        _snap_path = os.path.join(_tsdf_snap_dir, f"tsdf_step_{pose_i+1:04d}.ply")
                        o3d.io.write_point_cloud(_snap_path, _pcd)
                        print(f"[TSDF snap] {_tsdf_np.shape[0]} pts → {_snap_path}")
                    except Exception as _e:
                        print(f"[TSDF snap] Erreur : {_e}")
            else:
                _n_nav_failed += 1
                pose_arr = tuple(next_pose.cpu().numpy())
                _skipped_poses.add(_pose_key(next_idx))
                bk = _base_key(pose_arr)
                _failed_base_keys.add(bk)
                print(
                    f"[Maillon4] Navigation échouée pour la pose {next_idx} — "
                    f"blacklistée (idx + base {bk})."
                )
                _decision['nav_result'] = 'failed'
                _decisions.append(_decision)
                _save_decisions_log()
                continue  # échec : ne compte pas comme une pose réalisée

        else:
            # Fallback simulation : interpolation + capture via mesh.
            interpolation_step = 1
            for _ in range(camera.n_interpolation_steps):
                camera.update_camera(next_idx, interpolation_step=interpolation_step)
                camera.capture_image(mesh)
                interpolation_step += 1

        pose_i += 1
        _save_partial_summary()

    # ── Résultat ──────────────────────────────────────────────────────────────
    print("Coverage Evolution:", coverage_evolution)

    def _stats_summary(lst):
        if not lst:
            return {'n': 0, 'mean_s': None, 'min_s': None, 'max_s': None, 'total_s': None}
        return {
            'n'      : len(lst),
            'mean_s' : round(sum(lst) / len(lst), 2),
            'min_s'  : round(min(lst), 2),
            'max_s'  : round(max(lst), 2),
            'total_s': round(sum(lst), 2),
        }

    run_stats = {
        'n_nav_success'         : _n_nav_success,
        'n_nav_failed'          : _n_nav_failed,
        'n_skipped_interactive' : _n_skipped_interactive,
        'nav_time'              : _stats_summary(_t_nav_list),
        'capture_time'          : _stats_summary(_t_capture_list),
        'beam_search_time'      : _stats_summary(_t_beam_list),
        'total_compute_s'       : round(time.perf_counter() - _t_run_start, 1),
    }

    return (
        coverage_evolution,
        camera.X_cam_history,
        camera.V_cam_history,
        full_pc,
        full_pc_colors,
        full_pc_idx,
        run_stats,
    )
