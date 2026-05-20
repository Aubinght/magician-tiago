#!/usr/bin/env python3
"""
room_scan_manual.py — Reconstruction 3D manuelle commandée par l'utilisateur.

Ce script reproduit exactement la logique de reconstruction qu'utilise MAGICIAN
(TSDFFusion, intrinsèques ROS, pose FK map→base @ base→cam → TSDF) mais piloté à la main
plutôt qu'automatiquement. Il sert à calibrer et valider la chaîne de perception
avant le déploiement autonome.

─────────────────────────────────────────────────────────────────────────
USAGE
─────────────────────────────────────────────────────────────────────────
    python tiago_integration/room_scan_manual.py \\
        [--room-x 6.0] [--room-z 4.0] [--room-y 3.0] \\
        [--voxel 0.04] [--save-dir output_scan]

─────────────────────────────────────────────────────────────────────────
COMMANDES REPL
─────────────────────────────────────────────────────────────────────────
    stop                              — ARRÊT D'URGENCE : stoppe la base immédiatement
    capture                           — capture à la position courante et intègre
    go  <x> <y> [theta_deg]          — navigue vers (x, y, θ°) puis capture
    gos <x> <y> [theta_deg] [dist_m] — idem go, avec détection de collision
    pose <x> <y> [theta_deg]         — recale la position AMCL sur la carte (sans bouger)
    where                             — affiche la position courante dans la carte
    save [fichier.ply]                — sauvegarde le nuage coloré final
    view                              — ouvre la visu Open3D interactive
    status                            — statistiques et qualité du dernier merge
    help                              — cette aide
    quit | exit                       — quitter proprement

─────────────────────────────────────────────────────────────────────────
PIPELINE (identique à MAGICIAN)
─────────────────────────────────────────────────────────────────────────
    1. Capture RGB-D + pose TF      capture_rgbd_with_pose_fk()
    2. Lecture depth PNG uint16 mm → float32 m
    3. Intrinsèques caméra via ROS CameraInfo
    4. Intégration TSDF coloré      TSDFFusion.integrate()
    5. Extraction nuage coloré      extract_colored_pcd()
    6. Évaluation qualité merge     Δ voxels occupés + overlap estimé
    7. Sauvegarde PLY coloré

─────────────────────────────────────────────────────────────────────────
RENDU COULEUR
─────────────────────────────────────────────────────────────────────────
TSDFFusion stocke RGB8 dans le volume TSDF (identique à ce que MAGICIAN
utilisera en déploiement réel).  Les fichiers PLY sauvegardés sont colorés.

─────────────────────────────────────────────────────────────────────────
SORTIE
─────────────────────────────────────────────────────────────────────────
    <save-dir>/scan_0001.ply, scan_0002.ply … — état après chaque capture
    <save-dir>/scan_final.ply                  — nuage final (commande save)
    <save-dir>/scan_log.json                   — log des métriques
"""

from __future__ import annotations

import sys
import os
import argparse
import getpass
import datetime
import time
import math
import json

import numpy as np
import open3d as o3d
import cv2

# --- sys.path: script runnable depuis n'importe quel répertoire -----------
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "tiago_commandes"))

from telecommande.client import TiagoClient
from telecommande.capture_rgbd_pose import capture_rgbd_with_pose_fk
from telecommande.goto_safe import goto_safe
from telecommande.set_pose import set_pose
from telecommande.get_current_pose import get_current_pose
from telecommande.move_base import move as _move_base
from magician_bridge import navigate_to, set_head_tilt, head_capture_context
from tiago_integration.tsdf_fusion import TSDFFusion
from tiago_integration.rtabmap_pose import RtabmapPoseWrapper


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

DEPTH_SCALE = 1000.0     # Orbbec Astra S: valeurs uint16 PNG en mm

# Valeurs de secours si la lecture ROS CameraInfo échoue
XTION_DEFAULTS = {
    "width": 640, "height": 480,
    "fx": 521.82, "fy": 521.83,
    "cx": 331.75, "cy": 236.73,
}

ICP_VOXEL_SIZE  = 0.02   # sous-échantillonnage Colored ICP (m)
ICP_FITNESS_MIN = 0.30   # seuil fitness en dessous duquel la pose TF est conservée


# ---------------------------------------------------------------------------
# Diagnostic ROS
# ---------------------------------------------------------------------------

_KEY_NODES = ["move_base", "rtabmap", "amcl", "robot_state_publisher"]


def run_ros_diag(client: TiagoClient) -> None:
    """Affiche un diagnostic ROS : nœuds actifs et derniers WARN/ERROR (3 s)."""

    # 1. Nœuds actifs ---------------------------------------------------
    out, _ = client.execute_command("rosnode list 2>/dev/null")
    active = [l.strip() for l in (out or "").splitlines() if l.strip()]
    print("\n  Nœuds ROS clés :")
    for node in _KEY_NODES:
        found = any(node in n for n in active)
        mark = "OK " if found else "!! "
        print(f"    [{mark}]  {node}")
    print()
    print("  Tous les nœuds actifs :")
    for n in sorted(active):
        print(f"    {n}")

    # 2. Logs /rosout_agg (WARN / ERROR / FATAL) -------------------------
    remote_code = """
import rospy
from rosgraph_msgs.msg import Log
msgs = []
def cb(msg):
    if msg.level >= 4:
        lvl = {4:'WARN', 8:'ERROR', 16:'FATAL'}.get(msg.level, str(msg.level))
        msgs.append(f"[{lvl}][{msg.name}] {msg.msg}")
rospy.init_node('ssh_diag_logs', anonymous=True, disable_signals=True)
rospy.Subscriber('/rosout_agg', Log, cb)
rospy.sleep(3.0)
if msgs:
    for m in msgs[-30:]:
        print(m)
else:
    print('DIAG_CLEAN')
"""
    try:
        with client.sftp.file('/tmp/tiago_diag.py', 'w') as f:
            f.write(remote_code)
        print("\n  Logs ROS (3 s — WARN/ERROR/FATAL) :")
        out, err = client.execute_command("timeout 8 python3 /tmp/tiago_diag.py")
        lines = [l for l in (out or "").splitlines() if l.strip()]
        if not lines or lines[-1] == "DIAG_CLEAN":
            print("  Aucun WARN/ERROR/FATAL dans /rosout_agg.")
        else:
            for l in lines:
                print(f"    {l}")
        if err and err.strip():
            print(f"\n  stderr du diagnostic :\n    {err.strip()[:400]}")
    except Exception as exc:
        print(f"  Erreur diagnostic : {exc}")
    print()


# ---------------------------------------------------------------------------
# Récupération moteurs
# ---------------------------------------------------------------------------

def run_service_diag(client: TiagoClient) -> None:
    """Liste les services et nœuds ROS liés au contrôle tête/gaze/sécurité."""

    remote_code = """
import subprocess, sys

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
    return r.stdout.strip()

print("=== rosservice list | grep -iE 'gaze|head|neck|startup|safety' ===")
out = run("rosservice list 2>/dev/null | grep -iE 'gaze|head|neck|startup|safety'")
print(out if out else "(aucun)")

print()
print("=== rosnode list | grep -iE 'gaze|head|manager|face|follow|neck' ===")
out = run("rosnode list 2>/dev/null | grep -iE 'gaze|head|manager|face|follow|neck'")
print(out if out else "(aucun)")

print()
print("=== /pal_startup_control/get_state (services geres par PAL) ===")
out = run("rosservice call /pal_startup_control/get_state '{}' 2>/dev/null")
print(out if out else "(service indisponible)")
"""
    try:
        with client.sftp.file('/tmp/tiago_service_diag.py', 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command("timeout 15 python3 /tmp/tiago_service_diag.py 2>/dev/null")
        lines = (out or "").splitlines()
        for line in lines:
            print(f"  {line}")
        if err and err.strip():
            print(f"  stderr: {err.strip()[:300]}")
    except Exception as exc:
        print(f"  Erreur service_diag : {exc}")
    print()


def run_motor_recover(client: TiagoClient) -> None:
    """Réinitialise les contrôleurs moteurs sans redémarrer le robot.

    Séquence :
      1. Arrêt puis redémarrage du torso_controller via controller_manager
      2. Tentative d'appel des services de reset PAL (mm11, rtt_deployer)
      3. Rapport des services de recovery disponibles
    """
    remote_script = r"""#!/bin/bash
set -o pipefail
# Source l'env ROS PAL (essaie les deux emplacements courants)
for setup in /opt/pal/ferrum/setup.bash /opt/ros/melodic/setup.bash /opt/ros/noetic/setup.bash; do
    [ -f "$setup" ] && source "$setup" && break
done

echo "=== Services reset disponibles ==="
rosservice list 2>/dev/null | grep -iE 'reset|recover|clear_error|emergency|mm11' || echo "(aucun)"

echo "=== Etat pal_navigation_sm ==="
rosservice call /pal_navigation_sm/get_state 2>/dev/null || echo "(service indisponible)"

echo "=== Stop torso_controller ==="
rosservice call /controller_manager/switch_controller \
  "{start_controllers: [], stop_controllers: ['torso_controller'], strictness: 1, start_asap: false, timeout: 0.0}" \
  2>&1 | grep -E 'ok|error|True|False' || echo "(echec)"

sleep 1

echo "=== Start torso_controller ==="
rosservice call /controller_manager/switch_controller \
  "{start_controllers: ['torso_controller'], stop_controllers: [], strictness: 1, start_asap: false, timeout: 0.0}" \
  2>&1 | grep -E 'ok|error|True|False' || echo "(echec)"

echo "=== Tentative reset emergency ==="
for srv in $(rosservice list 2>/dev/null | grep -iE 'emergency|clear|collision'); do
    echo -n "  $srv → "
    rosservice call "$srv" 2>&1 | head -1 || echo "(echec)"
done

echo "RECOVER_DONE"
"""
    try:
        with client.sftp.file('/tmp/tiago_recover.sh', 'w') as f:
            f.write(remote_script)
        print("\n  Réinitialisation moteurs en cours...")
        out, err = client.execute_command("bash /tmp/tiago_recover.sh 2>&1")
        lines = [l.rstrip() for l in (out or "").splitlines()]
        for line in lines:
            print(f"  {line}")
        if err and err.strip():
            print(f"  stderr : {err.strip()[:300]}")
    except Exception as exc:
        print(f"  Erreur recover : {exc}")
    print()


# ---------------------------------------------------------------------------
# Pose courante
# ---------------------------------------------------------------------------

# get_current_pose moved to telecommande/get_current_pose.py


# ---------------------------------------------------------------------------
# Intrinsèques caméra
# ---------------------------------------------------------------------------

def get_camera_intrinsics(
    client: TiagoClient,
    topic: str = "/xtion/depth_registered/camera_info",
) -> dict:
    """Récupère les intrinsèques caméra depuis ROS via SSH.

    Retourne un dict {width, height, fx, fy, cx, cy}.
    Se rabat sur XTION_DEFAULTS si le topic est inaccessible.
    """
    remote_code = f"""
import json, rospy, sys
from sensor_msgs.msg import CameraInfo
try:
    rospy.init_node('ssh_caminfo_scan', anonymous=True, disable_signals=True)
    msg = rospy.wait_for_message('{topic}', CameraInfo, timeout=5.0)
    print(json.dumps({{'width': msg.width, 'height': msg.height,
                        'fx': msg.K[0], 'fy': msg.K[4],
                        'cx': msg.K[2], 'cy': msg.K[5]}}))
except Exception as e:
    print(str(e), file=sys.stderr)
    sys.exit(1)
"""
    try:
        with client.sftp.file('/tmp/tiago_caminfo_scan.py', 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command("python3 /tmp/tiago_caminfo_scan.py")
        return json.loads(out.splitlines()[-1])
    except Exception as exc:
        print(f"[caminfo] Fallback aux valeurs Xtion par défaut ({exc!r})")
        return XTION_DEFAULTS.copy()


def intrinsics_to_o3d(info: dict) -> o3d.camera.PinholeCameraIntrinsic:
    return o3d.camera.PinholeCameraIntrinsic(
        width=int(info["width"]),
        height=int(info["height"]),
        fx=float(info["fx"]),
        fy=float(info["fy"]),
        cx=float(info["cx"]),
        cy=float(info["cy"]),
    )


# ---------------------------------------------------------------------------
# Extraction colorée depuis TSDFFusion
# ---------------------------------------------------------------------------

def extract_colored_pcd(tsdf: TSDFFusion, weight_threshold: float = 0.5) -> o3d.geometry.PointCloud:
    """Extrait le nuage de points coloré du volume TSDF.

    Retourne un o3d.geometry.PointCloud avec .points et .colors remplis.
    Fonctionne sur les deux chemins GPU (VoxelBlockGrid) et CPU (ScalableTSDFVolume).
    """
    if tsdf.use_gpu:
        # Le VoxelBlockGrid stocke les couleurs comme attribut uint8 (R, G, B).
        pcd_t = tsdf._vbg.extract_point_cloud(weight_threshold=weight_threshold)
        pcd = pcd_t.to_legacy()   # o3d.geometry.PointCloud legacy avec couleurs
    else:
        # ScalableTSDFVolume avec TSDFVolumeColorType.RGB8 → couleurs incluses
        pcd = tsdf._volume.extract_point_cloud()
    return pcd


# ---------------------------------------------------------------------------
# Qualité du merge
# ---------------------------------------------------------------------------

def compute_merge_quality(n_before: int, n_after: int) -> dict:
    """Calcule des métriques de qualité de fusion à partir du nombre de points.

    Métriques retournées:
        new_points   — points ajoutés lors de cette intégration
        gain_pct     — % d'augmentation du nuage
        overlap_rate — estimation de l'overlap avec la zone déjà reconstruite
                       0.0 = zone entièrement nouvelle, 1.0 = aucun nouveau point
    """
    delta = n_after - n_before
    if n_before == 0:
        overlap = 0.0
        gain_pct = 100.0
    else:
        overlap = max(0.0, min(1.0, 1.0 - delta / n_before))
        gain_pct = 100.0 * delta / n_before
    return {
        "n_before": n_before,
        "n_after": n_after,
        "new_points": delta,
        "gain_pct": gain_pct,
        "overlap_rate": overlap,
    }


# ---------------------------------------------------------------------------
# ICP helpers
# ---------------------------------------------------------------------------

def _build_pcd_cam(
    depth_m: np.ndarray,
    color_np: np.ndarray,
    intrinsic: o3d.camera.PinholeCameraIntrinsic,
) -> o3d.geometry.PointCloud:
    """Back-project depth + RGB into a colored point cloud in camera frame."""
    fx = intrinsic.intrinsic_matrix[0, 0]
    fy = intrinsic.intrinsic_matrix[1, 1]
    cx = intrinsic.intrinsic_matrix[0, 2]
    cy = intrinsic.intrinsic_matrix[1, 2]
    H, W = depth_m.shape
    u, v  = np.meshgrid(np.arange(W), np.arange(H))
    Z     = depth_m
    valid = Z > 0
    pts    = np.stack([(u - cx) * Z / fx, (v - cy) * Z / fy, Z], axis=2)[valid]
    colors = color_np[valid].astype(np.float32) / 255.0
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts.astype(np.float32))
    pcd.colors = o3d.utility.Vector3dVector(colors)
    return pcd


def _refine_pose_icp(
    pcd_ref: o3d.geometry.PointCloud,
    pcd_src: o3d.geometry.PointCloud,
    init: np.ndarray,
    voxel: float,
) -> tuple[np.ndarray, float]:
    """Affine init (T_ref_src) par Colored ICP. Retourne (T_refined, fitness)."""
    ds_ref = pcd_ref.voxel_down_sample(voxel * 2)
    ds_src = pcd_src.voxel_down_sample(voxel * 2)
    kd = o3d.geometry.KDTreeSearchParamHybrid(radius=voxel * 6, max_nn=30)
    ds_ref.estimate_normals(kd)
    ds_src.estimate_normals(kd)
    try:
        reg = o3d.pipelines.registration.registration_colored_icp(
            source=ds_src,
            target=ds_ref,
            max_correspondence_distance=voxel * 10,
            init=init,
            estimation_method=o3d.pipelines.registration.TransformationEstimationForColoredICP(),
            criteria=o3d.pipelines.registration.ICPConvergenceCriteria(
                max_iteration=100, relative_fitness=1e-6, relative_rmse=1e-6,
            ),
        )
        return reg.transformation, reg.fitness
    except RuntimeError:
        # Pas de correspondances (zones non chevauchantes) — pose initiale conservée
        return init, 0.0


# ---------------------------------------------------------------------------
# RoomScanner
# ---------------------------------------------------------------------------

class RoomScanner:
    """Orchestre la boucle capture → TSDF → nuage coloré → sauvegarde."""

    def __init__(
        self,
        client: TiagoClient,
        tsdf: TSDFFusion,
        cam_intrinsic: o3d.camera.PinholeCameraIntrinsic,
        save_dir: str = "output_scan",
        use_icp: bool = False,
        icp_fitness_min: float = ICP_FITNESS_MIN,
    ) -> None:
        self.client           = client
        self.tsdf             = tsdf
        self.cam_intrinsic    = cam_intrinsic
        self.save_dir         = save_dir
        self.use_icp          = use_icp
        self.icp_fitness_min  = icp_fitness_min
        self.n_captures       = 0
        self.n_points_last    = 0
        self.history: list[dict] = []
        self._last_pcd_cam:   o3d.geometry.PointCloud | None = None
        self._last_extrinsic: np.ndarray | None              = None
        os.makedirs(save_dir, exist_ok=True)

    # ------------------------------------------------------------------
    # Capture + intégration
    # ------------------------------------------------------------------

    def capture_and_integrate(
        self,
        command: str = "capture",
        commanded_head_tilt_rad: float | None = None,
    ) -> dict | None:
        """Capture RGB-D + pose à la position courante, intègre dans TSDF.

        commanded_head_tilt_rad: si fourni, attend que la tête soit stable à cet
            angle avant de déclencher la capture (évite les poses aberrantes dues
            au head manager PAL).  None = pas d'attente (ex: capture manuelle REPL).

        Retourne un dict de métriques (qualité du merge) ou None si échec.
        """
        print("[Scanner] Capture RGB-D + pose (FK)...")
        data = capture_rgbd_with_pose_fk(
            self.client,
            head_tilt_rad=commanded_head_tilt_rad,
            parent_map='map',
            parent_base='base_footprint',
            child_cam='xtion_depth_optical_frame',
        )
        if data is None:
            print("[Scanner] Capture échouée.")
            return None

        rgb_path   = data["rgb_path"]
        depth_path = data["depth_path"]
        trans      = data["translation"]
        quat       = data["quaternion"]
        head_joints = data.get("head_joints", {"head_1": None, "head_2": None})
        pose_source = data.get("pose_source", "unknown")

        # --- Lecture depth PNG (uint16 mm → float32 m) ---------------------
        depth_raw = cv2.imread(depth_path, cv2.IMREAD_UNCHANGED)
        if depth_raw is None:
            print(f"[Scanner] Impossible de lire la depth : {depth_path}")
            return None
        if depth_raw.dtype != np.uint16:
            print(f"[Scanner] Encodage depth inattendu ({depth_raw.dtype}) — "
                  "attendu uint16 PNG Orbbec.")
            return None
        depth_m = depth_raw.astype(np.float32) / DEPTH_SCALE

        # --- Lecture RGB (BGR → RGB uint8) ---------------------------------
        bgr = cv2.imread(rgb_path)
        if bgr is None:
            print(f"[Scanner] Impossible de lire le RGB : {rgb_path}")
            return None
        color_np = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)   # (H, W, 3) uint8

        # --- Pose TF → extrinsic world→camera ------------------------------
        pose_wrapper = RtabmapPoseWrapper()
        pose_wrapper.update_from_tf(trans, quat)
        extrinsic = pose_wrapper.get_extrinsic()   # (4,4) float64

        # --- Raffinement Colored ICP (optionnel) ---------------------------
        icp_fitness = None
        if self.use_icp:
            pcd_cam = _build_pcd_cam(depth_m, color_np, self.cam_intrinsic)
            if self._last_pcd_cam is not None and self._last_extrinsic is not None:
                T_init = self._last_extrinsic @ np.linalg.inv(extrinsic)
                T_ref, fitness = _refine_pose_icp(
                    self._last_pcd_cam, pcd_cam, T_init, ICP_VOXEL_SIZE
                )
                icp_fitness = round(float(fitness), 4)
                if fitness >= self.icp_fitness_min:
                    extrinsic = np.linalg.inv(T_ref) @ self._last_extrinsic
                    print(f"[ICP] fitness={fitness:.3f} -- pose raffinee")
                else:
                    print(f"[ICP] fitness={fitness:.3f} -- pose TF conservee "
                          f"(seuil {self.icp_fitness_min:.2f})")
            self._last_pcd_cam   = pcd_cam
            self._last_extrinsic = extrinsic

        # --- Intégration TSDF ----------------------------------------------
        n_before = self.n_points_last
        self.tsdf.integrate(depth_m, color_np, self.cam_intrinsic, extrinsic)

        # --- Extraction nuage coloré + métriques ---------------------------
        pcd     = extract_colored_pcd(self.tsdf)
        n_after = len(pcd.points)
        quality = compute_merge_quality(n_before, n_after)

        self.n_captures    += 1
        self.n_points_last  = n_after

        # --- Sauvegarde automatique de l'état courant ----------------------
        auto_ply = os.path.join(self.save_dir, f"scan_{self.n_captures:04d}.ply")
        o3d.io.write_point_cloud(auto_ply, pcd)

        # --- Log JSON -------------------------------------------------------
        entry = {
            "capture_idx":  self.n_captures,
            "command":      command,
            "timestamp":    datetime.datetime.now().isoformat(),
            "translation":  list(trans),
            "quaternion":   list(quat),
            "pose_source":  pose_source,
            "head_joints":  head_joints,
            "commanded_tilt_rad": commanded_head_tilt_rad,
            "rgb_path":     rgb_path,
            "depth_path":   depth_path,
            "ply_path":     auto_ply,
            **quality,
        }
        if icp_fitness is not None:
            entry["icp_fitness"] = icp_fitness
        self.history.append(entry)
        self._save_log()

        return entry

    # ------------------------------------------------------------------
    # Navigation + capture
    # ------------------------------------------------------------------



    def navigate_and_capture(
        self, x: float, y: float, theta_deg: float = 0.0, head_tilt_deg: float = 0.0
    ) -> bool:
        """Navigue vers (x, y, theta_deg) puis capture."""
        theta_rad = math.radians(theta_deg)
        tilt_rad  = math.radians(head_tilt_deg)
        print(f"[Scanner] Navigation → x={x:.2f} m  y={y:.2f} m  θ={theta_deg:.1f}°  "
              f"tête={head_tilt_deg:.1f}°")
        ok = navigate_to(self.client, x, y, theta_rad)
        if not ok:
            print("[Scanner] Navigation échouée.")
            return False
        print(f"[Scanner] Arrivé. Inclinaison tête → {head_tilt_deg:.1f}°...")
        time.sleep(0.3)
        with head_capture_context(self.client, tilt_rad):
            result = self.capture_and_integrate(command="go", commanded_head_tilt_rad=tilt_rad)
        return result is not None

    def navigate_and_capture_safe(
        self, x: float, y: float, theta_deg: float = 0.0,
        safe_dist: float = 0.15, head_tilt_deg: float = 0.0
    ) -> bool:
        """Navigue vers (x, y, theta_deg) avec détection de collision, puis capture.

        Surveille en continu le laser avant, le laser arrière et la caméra de profondeur.
        Annule le goal si un obstacle passe sous safe_dist (mètres) pendant le trajet.
        """
        theta_rad = math.radians(theta_deg)
        tilt_rad  = math.radians(head_tilt_deg)
        print(
            f"[Scanner] Navigation sûre → x={x:.2f} m  y={y:.2f} m  "
            f"θ={theta_deg:.1f}°  safe_dist={safe_dist:.2f} m  tête={head_tilt_deg:.1f}°"
        )
        out = goto_safe(self.client, x, y, theta_rad, safe_dist)
        if not out:
            print("[Scanner] Navigation échouée (pas de réponse du robot).")
            return False

        _print_rosout_logs(out)

        if "NAVIGATE_RESULT:SUCCESS" in out:
            print("[Scanner] Arrivé au but.")
        elif "STOPPED_BY_OBSTACLE" in out:
            # Ne pas capturer si le robot s'est arrêté en chemin : la pose réelle est inconnue
            # et intégrer ce frame corromprait le TSDF. Pour MAGICIAN, la pose reste non visitée
            # → le beam search choisira une autre vue depuis la position courante (RTAB-Map
            # maintient la localisation même à mi-trajectoire).
            print("[Scanner] Navigation interrompue par obstacle :")
            _log_obstacle_debug(out)
            print("[Scanner] Capture annulée — pose non marquée visitée.")
            return False
        else:
            result_line = next((l for l in out.splitlines() if l.startswith("NAVIGATE_RESULT:")), out.strip())
            print(f"[Scanner] Navigation échouée : {result_line}")
            return False

        print(f"[Scanner] Inclinaison tête → {head_tilt_deg:.1f}°...")
        time.sleep(0.3)
        with head_capture_context(self.client, tilt_rad):
            result = self.capture_and_integrate(command="gos", commanded_head_tilt_rad=tilt_rad)
        return result is not None

    # ------------------------------------------------------------------
    # Sauvegarde / visualisation
    # ------------------------------------------------------------------

    def save_final_ply(self, path: str | None = None) -> str:
        if path is None:
            path = os.path.join(self.save_dir, "scan_final.ply")
        pcd = extract_colored_pcd(self.tsdf)
        o3d.io.write_point_cloud(path, pcd)
        n = len(pcd.points)
        print(f"  Sauvegardé : {path}  ({n:,} points)")
        return path

    def view(self) -> None:
        pcd = extract_colored_pcd(self.tsdf)
        if len(pcd.points) == 0:
            print("  Nuage vide — rien à afficher.")
            return
        print("  Ouverture visualiseur Open3D (fermer la fenêtre pour reprendre)...")
        o3d.visualization.draw_geometries(
            [pcd],
            window_name="TIAGo Room Scan",
            point_show_normal=False,
        )

    def print_status(self) -> None:
        print(f"\n  Captures effectuées : {self.n_captures}")
        print(f"  Points dans le TSDF : {self.n_points_last:,}")
        icp_mode = (f"actif (seuil fitness >= {self.icp_fitness_min:.2f})"
                    if self.use_icp else "inactif")
        print(f"  Mode ICP             : {icp_mode}")
        if self.history:
            last = self.history[-1]
            q = _overlap_label(last["overlap_rate"])
            print(f"  Dernier merge :")
            print(f"    Position caméra  : {_fmt_trans(last['translation'])}")
            print(f"    Nouveaux points  : +{last['new_points']:,}  ({last['gain_pct']:+.1f}%)")
            print(f"    Overlap rate     : {last['overlap_rate']*100:.1f}%  → {q}")
            print(f"    PLY courant      : {last['ply_path']}")
        print()

    def print_pose(self) -> None:
        """Affiche la position courante du robot dans le frame 'map'."""
        print("[Scanner] Lecture de la pose (TF /map → /base_footprint)...")
        pose = get_current_pose(self.client)
        if pose is None:
            print("  Position indisponible — vérifier que RTAB-Map / AMCL est actif.")
            return
        print(f"\n  Position dans 'map' :")
        print(f"    x       = {pose['x']:.4f} m")
        print(f"    y       = {pose['y']:.4f} m")
        print(f"    yaw     = {pose['yaw_deg']:.2f}°")
        print()

    # ------------------------------------------------------------------
    # Interne
    # ------------------------------------------------------------------

    def _save_log(self) -> None:
        log_path = os.path.join(self.save_dir, "scan_log.json")
        with open(log_path, "w") as f:
            json.dump(self.history, f, indent=2)


# ---------------------------------------------------------------------------
# Helpers d'affichage
# ---------------------------------------------------------------------------

_SENSOR_LABELS = {
    'front': 'laser avant  (base du robot, arc ±30° devant)',
    'rear':  'laser arrière (base du robot, arc ±30° derrière)',
}

_SENSOR_FRAME_NOTE = {
    'front': 'distance mesurée depuis le capteur laser avant (bord avant de la base)',
    'rear':  'distance mesurée depuis le capteur laser arrière (bord arrière de la base)',
}


def _print_rosout_logs(out: str) -> None:
    """Affiche les lignes ROSLOG: (réseau) et FILELOG: (fichier) capturées pendant la navigation."""
    net_lines  = [l[len("ROSLOG:"):]  for l in out.splitlines() if l.startswith("ROSLOG:")]
    file_lines = [l[len("FILELOG:"):] for l in out.splitlines() if l.startswith("FILELOG:")]
    if not net_lines and not file_lines:
        return
    print("[ROS] Logs capturés pendant la navigation :")
    for line in net_lines:
        print(f"  [réseau] {line}")
    for line in file_lines:
        print(f"  [fichier] {line}")


def _log_obstacle_debug(out: str) -> None:
    """Parse et affiche les infos de debug de détection d'obstacle."""
    import re
    m = re.search(
        r'STOPPED_BY_OBSTACLE:trigger=(\w+):front=([\d.]+):rear=([\d.]+):threshold=([\d.]+)',
        out,
    )
    if not m:
        print(f"[Obstacle] {out.strip()}")
        return
    trigger   = m.group(1)
    front     = float(m.group(2))
    rear      = float(m.group(3))
    threshold = float(m.group(4))

    def _mark(sensor: str) -> str:
        return " ← DÉCLENCHEUR" if sensor == trigger else ""

    print(f"[Obstacle] Capteur déclencheur : {_SENSOR_LABELS.get(trigger, trigger)}")
    print(f"[Obstacle]   → {_SENSOR_FRAME_NOTE.get(trigger, '')}")
    print(f"[Obstacle] Distances au moment de l'arrêt (seuil = {threshold:.2f} m) :")
    print(f"[Obstacle]   laser avant  : {front:.3f} m{_mark('front')}")
    print(f"[Obstacle]   laser arrière: {rear:.3f} m{_mark('rear')}")


def _overlap_label(overlap: float) -> str:
    if overlap > 0.7:
        return "très bon (zone bien couverte, TSDF renforcé)"
    if overlap > 0.4:
        return "bon (extension + renforcement)"
    return "faible (nouvelle zone — couverture étendue)"


def _fmt_trans(t) -> str:
    return f"({t[0]:.2f}, {t[1]:.2f}, {t[2]:.2f}) m"


def _print_merge(result: dict) -> None:
    delta   = result["new_points"]
    overlap = result["overlap_rate"]
    print(f"\n  Nuage mis à jour :")
    print(f"    Points avant    : {result['n_before']:,}")
    print(f"    Points après    : {result['n_after']:,}")
    print(f"    Nouveaux        : +{delta:,}  ({result['gain_pct']:+.1f}%)")
    print(f"    Overlap rate    : {overlap*100:.1f}%  → {_overlap_label(overlap)}")
    print(f"    Enregistré      : {result['ply_path']}")
    print()


# ---------------------------------------------------------------------------
# REPL
# ---------------------------------------------------------------------------

_HELP = """
Commandes disponibles :

  --- Déplacement direct (sans capture automatique) ---
  fwd <dist_m> [speed_m/s]                     — avance en ligne droite (défaut 0.1 m/s)
  bwd <dist_m> [speed_m/s]                     — recule en ligne droite (défaut 0.1 m/s)
  turn <angle_deg> [speed_deg/s]               — tourne sur place : + = gauche, - = droite (défaut 17 °/s)
  stop                                          — ARRÊT D'URGENCE : stoppe immédiatement

  --- Capture ---
  capture                                       — capture à la position courante et intègre dans le TSDF

  --- Navigation autonome (navigue + capture automatique) ---
  go  <x> <y> [theta_deg] [head_tilt_deg]      — navigue vers (x, y, θ°), incline la tête puis capture
  gos <x> <y> [theta_deg] [dist_m] [tilt_deg]  — idem go, avec détection de collision
                                                   (annule si obstacle < dist_m, défaut 0.15 m)

  --- Carte / localisation ---
  pose <x> <y> [theta_deg]                     — recale la position AMCL sur la carte (sans bouger)
  where                                         — affiche la position courante dans la carte

  --- Diagnostic / outillage ---
  diag                                          — diagnostic ROS : nœuds actifs + logs WARN/ERROR (3 s)
  services                                      — liste les services/nœuds ROS liés à head/gaze/neck/safety
  recover                                       — réinitialise les contrôleurs moteurs (torso, arm…)
  icp [on|off]                                  — active/désactive le raffinement Colored ICP entre captures
  save [fichier.ply]                            — sauvegarde le nuage coloré final
  view                                          — ouvre la visu Open3D interactive
  status                                        — statistiques et qualité du dernier merge
  help                                          — cette aide
  quit | exit                                   — quitter proprement

Notes :
  fwd/bwd/turn déplacent le robot sans capturer — tapez 'capture' quand la position vous convient.
  Coordonnées go/gos : x, y en mètres dans le frame ROS 'map', theta en degrés.
  head_tilt_deg : 0 = neutre, positif = vers le haut (convention head_2_joint TIAGo natif).
"""


def _emergency_stop(client) -> None:
    """Publie vitesse zéro + annule le goal MoveBase actif."""
    remote_code = """
import rospy
import actionlib
from geometry_msgs.msg import Twist
from move_base_msgs.msg import MoveBaseAction

try:
    rospy.init_node('ssh_estop', anonymous=True, disable_signals=True)
except Exception:
    pass

pub = rospy.Publisher('/mobile_base_controller/cmd_vel', Twist, queue_size=1)
rospy.sleep(0.2)
for _ in range(10):
    pub.publish(Twist())
    rospy.sleep(0.05)

try:
    ac = actionlib.SimpleActionClient('move_base', MoveBaseAction)
    if ac.wait_for_server(rospy.Duration(1.0)):
        ac.cancel_all_goals()
except Exception:
    pass

print('ESTOP:OK')
"""
    remote_path = "/tmp/tiago_estop.py"
    try:
        with client.sftp.file(remote_path, "w") as f:
            f.write(remote_code)
        out, _ = client.execute_command(f"python3 {remote_path}")
        if "ESTOP:OK" in (out or ""):
            print("[STOP] Robot arrêté.")
        else:
            print(f"[STOP] Réponse : {out}")
    except Exception as exc:
        print(f"[STOP] Erreur : {exc}")


def run_repl(scanner: RoomScanner) -> None:
    print(_HELP)
    print("  TIAGo connecté. Commencer par 'capture' ou 'go <x> <y>'.")
    print()

    while True:
        try:
            line = input("Scan> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        parts = line.split()
        if not parts:
            continue
        cmd = parts[0].lower()

        if cmd in ("quit", "exit"):
            break
        elif cmd == "capture":
            result = scanner.capture_and_integrate()
            if result:
                _print_merge(result)
        elif cmd == "go":
            if len(parts) < 3:
                print("  Usage: go <x> <y> [theta_deg] [head_tilt_deg]")
                continue
            try:
                x         = float(parts[1])
                y         = float(parts[2])
                theta     = float(parts[3]) if len(parts) > 3 else 0.0
                head_tilt = float(parts[4]) if len(parts) > 4 else 0.0
            except ValueError:
                print("  Valeurs invalides — x, y, theta et head_tilt doivent être des nombres.")
                continue
            scanner.navigate_and_capture(x, y, theta, head_tilt)
            if scanner.history:
                _print_merge(scanner.history[-1])
        elif cmd == "gos":
            if len(parts) < 3:
                print("  Usage: gos <x> <y> [theta_deg] [safe_dist_m] [head_tilt_deg]")
                continue
            try:
                x         = float(parts[1])
                y         = float(parts[2])
                theta     = float(parts[3]) if len(parts) > 3 else 0.0
                safe_dist = float(parts[4]) if len(parts) > 4 else 0.15
                head_tilt = float(parts[5]) if len(parts) > 5 else 0.0
            except ValueError:
                print("  Valeurs invalides — x, y, theta, safe_dist et head_tilt doivent être des nombres.")
                continue
            scanner.navigate_and_capture_safe(x, y, theta, safe_dist, head_tilt)
            if scanner.history:
                _print_merge(scanner.history[-1])
        elif cmd in ("fwd", "forward"):
            if len(parts) < 2:
                print("  Usage: fwd <dist_m> [speed_m/s]  (défaut speed=0.1 m/s)")
                continue
            try:
                dist  = float(parts[1])
                speed = float(parts[2]) if len(parts) > 2 else 0.1
            except ValueError:
                print("  Valeurs invalides — dist et speed doivent être des nombres.")
                continue
            if dist <= 0 or speed <= 0:
                print("  dist et speed doivent être > 0.")
                continue
            duration = dist / speed
            print(f"[Scanner] Avance {dist:.2f} m à {speed:.2f} m/s ({duration:.1f} s)...")
            _move_base(scanner.client, speed, 0.0, duration)
        elif cmd in ("bwd", "backward"):
            if len(parts) < 2:
                print("  Usage: bwd <dist_m> [speed_m/s]  (défaut speed=0.1 m/s)")
                continue
            try:
                dist  = float(parts[1])
                speed = float(parts[2]) if len(parts) > 2 else 0.1
            except ValueError:
                print("  Valeurs invalides — dist et speed doivent être des nombres.")
                continue
            if dist <= 0 or speed <= 0:
                print("  dist et speed doivent être > 0.")
                continue
            duration = dist / speed
            print(f"[Scanner] Recule {dist:.2f} m à {speed:.2f} m/s ({duration:.1f} s)...")
            _move_base(scanner.client, -speed, 0.0, duration)
        elif cmd == "turn":
            if len(parts) < 2:
                print("  Usage: turn <angle_deg> [speed_deg/s]  (+ = gauche, - = droite, défaut speed=17 °/s)")
                continue
            try:
                angle_deg = float(parts[1])
                speed_deg = float(parts[2]) if len(parts) > 2 else 17.2
            except ValueError:
                print("  Valeurs invalides — angle et speed doivent être des nombres.")
                continue
            if abs(angle_deg) < 0.01 or speed_deg <= 0:
                print("  angle doit être non nul et speed > 0.")
                continue
            angle_rad = math.radians(angle_deg)
            speed_rad = math.radians(speed_deg)
            duration  = abs(angle_rad) / speed_rad
            direction = "gauche" if angle_rad > 0 else "droite"
            sign      = 1 if angle_rad > 0 else -1
            print(f"[Scanner] Tourne {angle_deg:+.1f}° ({direction}) à {speed_deg:.1f}°/s ({duration:.1f} s)...")
            _move_base(scanner.client, 0.0, sign * speed_rad, duration)
        elif cmd == "where":
            scanner.print_pose()
        elif cmd == "diag":
            run_ros_diag(scanner.client)
        elif cmd == "services":
            run_service_diag(scanner.client)
        elif cmd == "recover":
            run_motor_recover(scanner.client)
        elif cmd == "icp":
            if len(parts) >= 2:
                val = parts[1].lower()
                if val in ("on", "1", "true"):
                    scanner.use_icp = True
                    scanner._last_pcd_cam    = None
                    scanner._last_extrinsic  = None
                    print(f"  ICP active (seuil fitness >= {scanner.icp_fitness_min:.2f})")
                elif val in ("off", "0", "false"):
                    scanner.use_icp = False
                    print("  ICP desactive.")
                else:
                    print("  Usage: icp [on|off]")
            else:
                state = "actif" if scanner.use_icp else "inactif"
                print(f"  ICP : {state}  (seuil={scanner.icp_fitness_min:.2f})")
        elif cmd == "pose":
            if len(parts) < 3:
                print("  Usage: pose <x> <y> [theta_deg]")
                continue
            try:
                x     = float(parts[1])
                y     = float(parts[2])
                theta = float(parts[3]) if len(parts) > 3 else 0.0
            except ValueError:
                print("  Valeurs invalides — x, y et theta doivent être des nombres.")
                continue
            set_pose(scanner.client, x, y, math.radians(theta))
        elif cmd == "stop":
            _emergency_stop(scanner.client)
        elif cmd == "save":
            path = parts[1] if len(parts) > 1 else None
            scanner.save_final_ply(path)
        elif cmd == "view":
            scanner.view()
        elif cmd == "status":
            scanner.print_status()
        elif cmd == "help":
            print(_HELP)
        else:
            print(f"  Commande inconnue : '{cmd}'. Tapez 'help'.")


# ---------------------------------------------------------------------------
# Replay (offline reprocess d'un scan_log.json existant)
# ---------------------------------------------------------------------------

def _run_replay(args) -> None:
    """Rejoue un scan_log.json existant sans connexion SSH.

    Permet de comparer le même jeu de données avec/sans ICP en relançant
    la fusion sur les fichiers depth+RGB déjà sauvegardés.
    """
    with open(args.replay) as f:
        log: list[dict] = json.load(f)

    print(f"[Replay] {len(log)} frames depuis {args.replay}")
    cam_intrinsic = intrinsics_to_o3d(XTION_DEFAULTS)

    half_x = args.room_x / 2.0
    half_z = args.room_z / 2.0
    tsdf = TSDFFusion(
        x_min=[-half_x, 0.0,        -half_z],
        x_max=[ half_x, args.room_y,  half_z],
        voxel_size=args.voxel,
        depth_max=args.depth_max,
    )
    backend = "GPU (CUDA)" if tsdf.use_gpu else "CPU"
    mode_str = f"ICP (seuil={args.icp_min_fitness:.2f})" if args.icp else "sans ICP"
    print(f"[Replay] Backend={backend}  mode={mode_str}  save-dir={args.save_dir}")
    os.makedirs(args.save_dir, exist_ok=True)

    _last_pcd_cam:   o3d.geometry.PointCloud | None = None
    _last_extrinsic: np.ndarray | None              = None
    history: list[dict] = []

    for i, entry in enumerate(log):
        depth_path = entry["depth_path"]
        rgb_path   = entry["rgb_path"]
        trans      = entry["translation"]
        quat       = entry["quaternion"]

        depth_raw = cv2.imread(depth_path, cv2.IMREAD_UNCHANGED)
        if depth_raw is None:
            print(f"[Replay] Skip frame {i+1} — depth introuvable : {depth_path}")
            continue
        depth_m  = depth_raw.astype(np.float32) / DEPTH_SCALE

        bgr = cv2.imread(rgb_path)
        if bgr is None:
            print(f"[Replay] Skip frame {i+1} — RGB introuvable : {rgb_path}")
            continue
        color_np = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

        pose_wrapper = RtabmapPoseWrapper()
        pose_wrapper.update_from_tf(trans, quat)
        extrinsic = pose_wrapper.get_extrinsic()

        icp_fitness = None
        if args.icp:
            pcd_cam = _build_pcd_cam(depth_m, color_np, cam_intrinsic)
            if _last_pcd_cam is not None and _last_extrinsic is not None:
                T_init = _last_extrinsic @ np.linalg.inv(extrinsic)
                T_ref, fitness = _refine_pose_icp(
                    _last_pcd_cam, pcd_cam, T_init, ICP_VOXEL_SIZE
                )
                icp_fitness = round(float(fitness), 4)
                if fitness >= args.icp_min_fitness:
                    extrinsic = np.linalg.inv(T_ref) @ _last_extrinsic
                    print(f"  [ICP] frame {i+1}: fitness={fitness:.3f} -- raffinee")
                else:
                    print(f"  [ICP] frame {i+1}: fitness={fitness:.3f} -- TF conservee")
            _last_pcd_cam   = pcd_cam
            _last_extrinsic = extrinsic

        tsdf.integrate(depth_m, color_np, cam_intrinsic, extrinsic)
        pcd = extract_colored_pcd(tsdf)
        n   = len(pcd.points)

        auto_ply = os.path.join(args.save_dir, f"scan_{i+1:04d}.ply")
        o3d.io.write_point_cloud(auto_ply, pcd)

        new_entry = {**entry, "ply_path": auto_ply}
        if icp_fitness is not None:
            new_entry["icp_fitness"] = icp_fitness
        history.append(new_entry)
        print(f"[Replay] {i+1}/{len(log)} — {n:,} pts  ({auto_ply})")

    # PLY final
    final_ply = os.path.join(args.save_dir, "scan_final.ply")
    pcd_final = extract_colored_pcd(tsdf)
    o3d.io.write_point_cloud(final_ply, pcd_final)

    log_path = os.path.join(args.save_dir, "scan_log.json")
    with open(log_path, "w") as f:
        json.dump(history, f, indent=2)

    print(f"\n[Replay] Termine ({mode_str}) — {len(history)} frames, "
          f"{len(pcd_final.points):,} pts.")
    print(f"[Replay] PLY final : {final_ply}")


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reconstruction 3D manuelle d'une pièce avec TIAGo"
    )
    parser.add_argument("--host",      default="10.68.0.1",
                        help="IP du robot (défaut: 10.68.0.1)")
    parser.add_argument("--user",      default="pal",
                        help="Utilisateur SSH (défaut: pal)")
    parser.add_argument("--room-x",    type=float, default=6.0,
                        help="Longueur de la pièce axe X_mag/ROS-y (m, défaut: 6)")
    parser.add_argument("--room-z",    type=float, default=4.0,
                        help="Largeur de la pièce axe Z_mag/ROS-x (m, défaut: 4)")
    parser.add_argument("--room-y",    type=float, default=3.0,
                        help="Hauteur de la pièce (m, défaut: 3)")
    parser.add_argument("--voxel",     type=float, default=0.02,
                        help="Taille de voxel TSDF en mètres (défaut: 0.02 = 2 cm)")
    parser.add_argument("--depth-max", type=float, default=6.0,
                        help="Profondeur max valide en mètres (défaut: 6.0)")
    parser.add_argument("--save-dir",  default="output_scan",
                        help="Dossier de sortie pour les PLY et logs")
    parser.add_argument("--replay",    default=None,
                        metavar="SCAN_LOG_JSON",
                        help="Rejoue un scan_log.json existant sans connexion SSH")
    parser.add_argument("--icp",             action="store_true",
                        help="Activer le raffinement Colored ICP entre captures")
    parser.add_argument("--icp-min-fitness", type=float, default=ICP_FITNESS_MIN,
                        help=f"Seuil fitness ICP minimum (défaut: {ICP_FITNESS_MIN})")
    args = parser.parse_args()

    if args.replay:
        _run_replay(args)
        return

    # --- Connexion SSH --------------------------------------------------------
    password = None
    pw_file = os.path.join(_ROOT, "tiago_commandes", "password.txt")
    if os.path.exists(pw_file):
        with open(pw_file) as f:
            password = f.read().strip()
    if not password:
        password = getpass.getpass(f"Password for {args.user}@{args.host}: ")

    client = TiagoClient(hostname=args.host, username=args.user, password=password)
    if not client.connect():
        sys.exit(1)

    try:
        # --- Intrinsèques caméra ------------------------------------------------
        print("[Scanner] Récupération des intrinsèques caméra via ROS...")
        cam_info = get_camera_intrinsics(client)
        print(f"  {cam_info}")
        cam_intrinsic = intrinsics_to_o3d(cam_info)

        # --- TSDF ---------------------------------------------------------------
        half_x = args.room_x / 2.0
        half_z = args.room_z / 2.0
        tsdf = TSDFFusion(
            x_min=[-half_x, 0.0,         -half_z],
            x_max=[ half_x, args.room_y,   half_z],
            voxel_size=args.voxel,
            depth_max=args.depth_max,
        )
        backend = "GPU (CUDA)" if tsdf.use_gpu else "CPU"
        print(f"[Scanner] TSDF initialisé — voxel={args.voxel*100:.0f} cm  "
              f"backend={backend}  profondeur_max={args.depth_max} m")
        print(f"[Scanner] Fichiers sauvegardés dans : {os.path.abspath(args.save_dir)}")

        # --- Lancement du REPL --------------------------------------------------
        scanner = RoomScanner(
            client=client,
            tsdf=tsdf,
            cam_intrinsic=cam_intrinsic,
            save_dir=args.save_dir,
            use_icp=args.icp,
            icp_fitness_min=args.icp_min_fitness,
        )

        run_repl(scanner)

        # --- Sauvegarde finale automatique --------------------------------------
        if scanner.n_captures > 0:
            final = scanner.save_final_ply()
            print(f"\n[Scanner] Scan terminé — {scanner.n_captures} captures, "
                  f"{scanner.n_points_last:,} points.")
            print(f"[Scanner] PLY final : {final}")
        else:
            print("[Scanner] Aucune capture — rien à sauvegarder.")

    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
