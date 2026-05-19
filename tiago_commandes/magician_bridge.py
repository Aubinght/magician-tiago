"""
magician_bridge.py — Maillons 1 et 2 de l'intégration MAGICIAN-TIAGo
=======================================================================

Ce module implémente les deux maillons qui permettent à la boucle de
planification MAGICIAN de piloter physiquement TIAGo.

─────────────────────────────────────────────────────────────────────────
OBJECTIF GLOBAL
─────────────────────────────────────────────────────────────────────────
MAGICIAN est un planificateur de next-best-view. À chaque itération, il
produit une pose 5D recommandée pour la caméra :

    [X_mag, Y_mag, Z_mag, elev_deg, azim_deg]  (unités internes MAGICIAN)

Ce module convertit cette pose en commandes concrètes pour TIAGo (Maillon 2)
et assure la navigation vers la cible (Maillon 1).

─────────────────────────────────────────────────────────────────────────
MAILLON 1 — navigate_to(client, x, y, theta_rad, timeout_s) → bool
─────────────────────────────────────────────────────────────────────────
Wrapper Python autour de l'action MoveBase ROS 1. Contrairement au script
CLI telecommande/aller_a.py, cette fonction est appelable directement depuis
Python et retourne un booléen (True = arrivée, False = échec ou timeout).

─────────────────────────────────────────────────────────────────────────
MAILLON 2 — magician_goal_to_tiago(pose) → TiagoGoal
─────────────────────────────────────────────────────────────────────────
Convertit la pose 5D MAGICIAN en commandes TIAGo :
  • Position (x_ros, y_ros) : horizontal, frame ROS 'map' (mètres)
  • Orientation θ_ros         : azimut → cap de la base (radians)
  • Inclinaison tête          : élévation → head_2_joint (radians)

La conversion applique :
  1. Facteur d'échelle interne MAGICIAN → mètres réels (÷ 10.0)
  2. Correspondance des axes MAGICIAN ↔ ROS (voir AXIS_CONVENTION)
  3. Correction de l'offset entre caméra et centre de base (voir TODO)

─────────────────────────────────────────────────────────────────────────
ATTENTES (prérequis à l'exécution)
─────────────────────────────────────────────────────────────────────────
  • TIAGo connecté (SSH, ROS 1 Noetic, MoveBase actif, RTAB-Map en cours)
  • Connexion SSH via TiagoClient (paramiko) déjà établie
  • La carte AMCL est chargée et la pose initiale est définie (set_pose)
  • Les constantes de calibration ci-dessous sont complétées après mesures
    (voir section ⚠️ TODO CALIBRATION ci-après)
  • Pour set_head_tilt : topic /head_controller/command accessible sur TIAGo

─────────────────────────────────────────────────────────────────────────
USAGE DEPUIS main.py
─────────────────────────────────────────────────────────────────────────
    from magician_bridge import MagicianTiagoBridge

    bridge = MagicianTiagoBridge(client)

    # Tester la conversion (sans bouger le robot) :
    goal = bridge.convert_goal((10.0, 12.0, 15.0, 10.0, 45.0))
    print(goal)

    # Naviguer vers un goal MAGICIAN (Maillon 1 + 2) :
    success = bridge.execute_goal(magician_pose)

    # Ou appeler depuis le REPL de main.py : commande 'm2_demo'
─────────────────────────────────────────────────────────────────────────
RÉFÉRENCES
─────────────────────────────────────────────────────────────────────────
  • tiago_integration/TIAGO_INTEGRATION.md  §§ Maillon 1 et Maillon 2
  • tiago_commandes/telecommande/aller_a.py  (logique MoveBase originale)
  • tiago_integration/rtabmap_pose.py        (conversion pose TF → extrinsic)
"""

from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Optional, Tuple


# =============================================================================
# ⚠️  CONSTANTES DE CALIBRATION — À MESURER SUR TIAGo AVANT UTILISATION
#
# Ces valeurs sont des approximations raisonnables, mais elles DOIVENT être
# confirmées ou corrigées par des mesures physiques.  Chaque TODO indique la
# commande ROS permettant d'obtenir la vraie valeur.
# =============================================================================

# Facteur d'échelle MAGICIAN : 1 unité interne = 0.1 mètre
# Source : paramètre 'scene_scale_factor' dans les configs MACARONS (= 10.0)
SCENE_SCALE_FACTOR: float = 10.0

# Correspondance des axes horizontaux MAGICIAN ↔ ROS (frame 'map')
# 'ZX' : axe Z MAGICIAN → axe x ROS,  axe X MAGICIAN → axe y ROS
# 'XZ' : axe X MAGICIAN → axe x ROS,  axe Z MAGICIAN → axe y ROS
# TODO : confirmer par calibration — déplacer TIAGo de +1 m en x_ROS,
#        lire la variation de la pose RTAB-Map, identifier quel axe MAGICIAN varie.
AXIS_CONVENTION: str = 'ZX'

# Hauteur de la caméra au-dessus du sol en mètres (tête en position neutre).
# Utilisée pour initialiser Y dans settings.json de la scène réelle.
# TODO : mesurer via : rosrun tf tf_echo /map /xtion_depth_optical_frame
#        (composante z quand le robot est sur sol plat, tête en position neutre)
CAMERA_HEIGHT_M: float = 1.1929

# Offset (m) entre le centre de la base mobile et la caméra, exprimé dans
# le repère local du robot (x = avant, y = gauche).
# TODO : mesurer via : rosrun tf tf_echo /base_footprint /xtion_depth_optical_frame
#        (composantes x et y de la translation)
CAMERA_OFFSET_X_M: float = 0.1852   # positif = caméra devant la base
CAMERA_OFFSET_Y_M: float = 0.1013   # positif = caméra à gauche de la base

# Convention TIAGo (vérifiée 2026-05-19 par FK) :
#   head_2_joint positif → tête monte (regard vers le haut)
#   head_2_joint négatif → tête descend (regard vers le bas)
# MAGICIAN utilise elev_deg > 0 = regard vers le bas, d'où HEAD_TILT_SIGN = -1.
HEAD_TILT_SIGN: int = -1

# Limites articulaires de la tête TIAGo (rad) — valeurs PAL Robotics standard
HEAD_TILT_MIN_RAD: float = -0.98   # ≈ -56° (regard vers le bas)
HEAD_TILT_MAX_RAD: float = 0.79    # ≈ +45° (regard vers le haut)
HEAD_PAN_MIN_RAD:  float = -1.24   # ≈ -71° (gauche)
HEAD_PAN_MAX_RAD:  float = 1.24    # ≈ +71° (droite)

# Timeout par défaut pour navigate_to (secondes).
# Augmenter si la salle est grande ou l'environnement encombré.
DEFAULT_NAVIGATION_TIMEOUT_S: int = 120


# =============================================================================
# Structures de données
# =============================================================================

@dataclass
class TiagoGoal:
    """
    Commandes TIAGo dérivées d'une pose 5D MAGICIAN.

    Attributs :
        x_ros         : Position cible en x dans le frame ROS 'map' (mètres).
        y_ros         : Position cible en y dans le frame ROS 'map' (mètres).
        theta_ros     : Orientation cible de la base (radians, frame 'map').
        head_tilt_rad : Consigne pour head_2_joint (radians).
                        Correspond à l'élévation de la caméra.
        head_pan_rad  : Consigne pour head_1_joint (radians).
                        Toujours 0.0 en Option A (base orientée dans la direction
                        de visée, tête droite devant).
    """
    x_ros: float
    y_ros: float
    theta_ros: float
    head_tilt_rad: float
    head_pan_rad: float = 0.0

    def __str__(self) -> str:
        return (
            f"TiagoGoal("
            f"x={self.x_ros:.3f} m, "
            f"y={self.y_ros:.3f} m, "
            f"θ={math.degrees(self.theta_ros):.1f}°, "
            f"head_tilt={math.degrees(self.head_tilt_rad):.1f}°)"
        )


# =============================================================================
# Maillon 2 — Conversion goal MAGICIAN → commandes TIAGo
# =============================================================================

def magician_goal_to_tiago(
    pose: Tuple[float, float, float, float, float],
    axis_convention: str = AXIS_CONVENTION,
) -> TiagoGoal:
    """
    Convertit une pose 5D MAGICIAN en commandes TIAGo. (Maillon 2)

    La pose MAGICIAN est représentée comme :
        [X_mag, Y_mag, Z_mag, elev_deg, azim_deg]
    en unités internes MAGICIAN (= mètres × SCENE_SCALE_FACTOR).

    Conventions MAGICIAN :
        • X_mag, Z_mag : position horizontale dans le repère interne.
        • Y_mag        : hauteur (ignorée — caméra fixe sur TIAGo).
        • elev_deg     : élévation de la caméra en degrés.
                         > 0° = regard vers le bas, 0° = regard horizontal.
        • azim_deg     : azimut du regard en degrés depuis +Z MAGICIAN.
                         (défini par get_cartesian_coords dans macarons_utils.py)

    La correspondance des axes X/Z MAGICIAN ↔ x/y ROS dépend de l'alignement
    physique de la scène et est fixée par AXIS_CONVENTION après calibration.

    Args:
        pose           : (X_mag, Y_mag, Z_mag, elev_deg, azim_deg) MAGICIAN.
        axis_convention: 'ZX' ou 'XZ' — voir AXIS_CONVENTION en en-tête.

    Returns:
        TiagoGoal avec les commandes base + tête prêtes à être exécutées.

    Raises:
        ValueError : si axis_convention est invalide.
    """
    magician_x, _magician_y, magician_z, elev_deg, azim_deg = pose
    s = SCENE_SCALE_FACTOR

    # --- Conversion de position (axes horizontaux) ---
    if axis_convention == 'ZX':
        # MAGICIAN Z → ROS x,  MAGICIAN X → ROS y
        # Azimut 0° = regard vers +Z MAGICIAN = regard vers +x ROS → θ = azim_deg
        x_cam = magician_z / s
        y_cam = magician_x / s
        theta = math.radians(azim_deg)
    elif axis_convention == 'XZ':
        # MAGICIAN X → ROS x,  MAGICIAN Z → ROS y
        # Azimut 0° = regard vers +Z MAGICIAN = regard vers +y ROS → θ = 90° - azim_deg
        x_cam = magician_x / s
        y_cam = magician_z / s
        theta = math.radians(90.0 - azim_deg)
    else:
        raise ValueError(
            f"axis_convention doit être 'ZX' ou 'XZ', reçu : {axis_convention!r}"
        )

    # --- Correction offset caméra → centre base mobile ---
    # La caméra n'est pas au centre de la base. MoveBase navigue vers le centre
    # de la base, donc on soustrait l'offset pour que la caméra finisse à la
    # position voulue après navigation.
    # Offset exprimé dans le repère local robot (x_robot = avant, y_robot = gauche)
    # Transformation en repère monde : T_world_offset = R(theta) × [offset_x, offset_y]
    x_ros = x_cam - (math.cos(theta) * CAMERA_OFFSET_X_M
                     - math.sin(theta) * CAMERA_OFFSET_Y_M)
    y_ros = y_cam - (math.sin(theta) * CAMERA_OFFSET_X_M
                     + math.cos(theta) * CAMERA_OFFSET_Y_M)

    # --- Inclinaison de la tête ---
    # elev_deg > 0 = la caméra MAGICIAN regarde vers le bas.
    # HEAD_TILT_SIGN × elev_deg oriente le head_2_joint dans le bon sens
    # (signe à vérifier sur le robot — voir TODO en en-tête).
    head_tilt_rad = HEAD_TILT_SIGN * math.radians(elev_deg)
    head_tilt_rad = max(HEAD_TILT_MIN_RAD, min(HEAD_TILT_MAX_RAD, head_tilt_rad))

    return TiagoGoal(
        x_ros=x_ros,
        y_ros=y_ros,
        theta_ros=theta,
        head_tilt_rad=head_tilt_rad,
        head_pan_rad=0.0,
    )


# =============================================================================
# Maillon 1 — navigate_to : navigation MoveBase appelable depuis Python
# =============================================================================

def navigate_to(
    client,
    x: float,
    y: float,
    theta_rad: float,
    timeout_s: int = DEFAULT_NAVIGATION_TIMEOUT_S,
) -> bool:
    """
    Envoie un goal MoveBase à TIAGo et bloque jusqu'à l'arrivée. (Maillon 1)

    Contrairement au script CLI telecommande/aller_a.py, cette fonction est
    directement appelable depuis Python et retourne un booléen clair.

    Le script ROS est envoyé et exécuté sur le robot via SSH/SFTP.  Le timeout
    est géré côté robot (wait_for_result avec Duration) pour éviter qu'un
    blocage SSH ne bloque indéfiniment le programme côté PC.

    Args:
        client    : TiagoClient avec connexion SSH/SFTP active.
        x, y      : Coordonnées cibles dans le frame 'map' (mètres).
        theta_rad : Orientation cible de la base (radians, frame 'map').
        timeout_s : Timeout en secondes.  Si le robot n'est pas arrivé après
                    ce délai, le goal est annulé et False est retourné.

    Returns:
        True  si GoalStatus == SUCCEEDED.
        False si ABORTED, PREEMPTED, timeout dépassé, ou erreur SSH.
    """
    remote_code = f"""
import sys
import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from rosgraph_msgs.msg import Log
import tf.transformations

rospy.init_node('ssh_navigate_to', anonymous=True, disable_signals=True)

# Capture les WARN/ERROR de tous les noeuds ROS pendant la navigation
_nav_logs = []
def _log_cb(msg):
    if msg.level >= 4:
        lvl = {{4:'WARN', 8:'ERROR', 16:'FATAL'}}.get(msg.level, str(msg.level))
        _nav_logs.append(f'[{{lvl}}][{{msg.name}}] {{msg.msg}}')
rospy.Subscriber('/rosout_agg', Log, _log_cb)

ac = actionlib.SimpleActionClient('move_base', MoveBaseAction)
if not ac.wait_for_server(rospy.Duration({timeout_s})):
    print('NAVIGATE_RESULT:TIMEOUT_SERVER')
    sys.exit(1)

goal = MoveBaseGoal()
goal.target_pose.header.frame_id = 'map'
goal.target_pose.header.stamp = rospy.Time.now()
goal.target_pose.pose.position.x = {x}
goal.target_pose.pose.position.y = {y}
goal.target_pose.pose.position.z = 0.0

q = tf.transformations.quaternion_from_euler(0, 0, {theta_rad})
goal.target_pose.pose.orientation.x = q[0]
goal.target_pose.pose.orientation.y = q[1]
goal.target_pose.pose.orientation.z = q[2]
goal.target_pose.pose.orientation.w = q[3]

print(f'Navigation vers x={x:.3f} m, y={y:.3f} m ...')
ac.send_goal(goal)
finished = ac.wait_for_result(rospy.Duration({timeout_s}))

if not finished:
    ac.cancel_goal()
    print('NAVIGATE_RESULT:TIMEOUT_GOAL')
    sys.exit(1)

state = ac.get_state()
status_text = ac.get_goal_status_text()
if state == actionlib.GoalStatus.SUCCEEDED:
    print('NAVIGATE_RESULT:SUCCESS')
else:
    print(f'NAVIGATE_RESULT:FAILED:{{state}}:{{status_text}}')
    for log in _nav_logs:
        print(f'NAVIGATE_LOG:{{log}}')
    sys.exit(1)
"""
    remote_path = '/tmp/tiago_navigate_to.py'
    try:
        with client.sftp.file(remote_path, 'w') as f:
            f.write(remote_code)
        print(
            f"[navigate_to] → x={x:.3f} m  y={y:.3f} m  "
            f"θ={math.degrees(theta_rad):.1f}°  (timeout={timeout_s}s) …"
        )
        run_cmd = f"bash -c 'source /opt/pal/gallium/setup.bash && python3 {remote_path}'"
        out, err = client.execute_command(run_cmd)
        lines = (out or '').strip().splitlines()

        # Toujours afficher la sortie ROS (hors NAVIGATE_LOG) pour diagnostic
        for line in lines:
            if not line.startswith('NAVIGATE_LOG:'):
                print(f"  [ROS] {line}")
        if err and err.strip():
            print(f"  [ROS stderr] {err.strip()}")

        for line in reversed(lines):
            if 'NAVIGATE_RESULT:' in line:
                success = 'NAVIGATE_RESULT:SUCCESS' in line
                if not success:
                    nav_logs = [l[len('NAVIGATE_LOG:'):] for l in lines
                                if l.startswith('NAVIGATE_LOG:')]
                    if nav_logs:
                        print("[navigate_to] Logs ROS pendant la navigation :")
                        for log in nav_logs:
                            print(f"  {log}")
                else:
                    print("[navigate_to] Navigation réussie.")
                return success

        print(f"[navigate_to] Réponse inattendue — sortie brute : {out!r}")
        return False
    except Exception as exc:
        print(f"[navigate_to] Exception SSH : {exc}")
        return False


# =============================================================================
# Commande de tête — helper pour Maillon 2 Option A
# =============================================================================

def set_head_tilt(
    client,
    head_tilt_rad: float,
    head_pan_rad: float = 0.0,
) -> bool:
    """
    Commande les joints de la tête TIAGo (head_1_joint et head_2_joint).

    Utilise le topic /head_controller/command (JointTrajectory ROS 1) pour
    un mouvement direct sans planification complexe.  La commande prend ~1 s.

    En Option A (base orientée dans la direction de visée) :
        • head_pan_rad  = 0.0    (tête droite devant)
        • head_tilt_rad = f(elev) (inclinaison selon l'élévation MAGICIAN)

    Args:
        client        : TiagoClient avec connexion SSH/SFTP active.
        head_tilt_rad : Consigne pour head_2_joint (radians).
                        Correspond à l'élévation de la caméra (voir HEAD_TILT_SIGN).
                        Saturé automatiquement dans [HEAD_TILT_MIN_RAD, HEAD_TILT_MAX_RAD].
        head_pan_rad  : Consigne pour head_1_joint (radians). Défaut 0.0.
                        Saturé dans [HEAD_PAN_MIN_RAD, HEAD_PAN_MAX_RAD].

    Returns:
        True  si la commande a été envoyée sans erreur SSH.
        False sinon (mais le mouvement a pu être partiellement exécuté).
    """
    tilt = max(HEAD_TILT_MIN_RAD, min(HEAD_TILT_MAX_RAD, head_tilt_rad))
    pan = max(HEAD_PAN_MIN_RAD,  min(HEAD_PAN_MAX_RAD,  head_pan_rad))

    remote_code = f"""
import rospy
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

try:
    rospy.init_node('ssh_set_head', anonymous=True, disable_signals=True)
except Exception:
    pass

pub = rospy.Publisher(
    '/head_controller/command',
    JointTrajectory,
    queue_size=1,
    latch=True,
)
rospy.sleep(0.3)

traj = JointTrajectory()
traj.joint_names = ['head_1_joint', 'head_2_joint']

pt = JointTrajectoryPoint()
pt.positions = [{pan}, {tilt}]
pt.time_from_start = rospy.Duration(1.0)
traj.points = [pt]

pub.publish(traj)
rospy.sleep(1.3)
print('HEAD_RESULT:SUCCESS')
"""
    remote_path = '/tmp/tiago_set_head.py'
    try:
        with client.sftp.file(remote_path, 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command(f'python3 {remote_path}')
        if 'HEAD_RESULT:SUCCESS' in (out or ''):
            return True
        if err:
            print(f"[set_head_tilt] Stderr : {err.strip()}")
        return False
    except Exception as exc:
        print(f"[set_head_tilt] Exception SSH : {exc}")
        return False


# =============================================================================
# PAL startup control — helper interne
# =============================================================================

def _pal_startup_call(client, action: str, name: str) -> None:
    """
    Appelle /pal_startup_control/{action} via rospy.ServiceProxy dans un script
    Python 2 exécuté sur le robot (pal_startup_msgs n'est disponible qu'avec
    le Python 2.7 livré par ROS — ne pas utiliser python3).

    Ne jamais utiliser rosnode kill à la place : PAL ne redémarre pas
    automatiquement les nœuds tués, ce qui casse des composants comme /mm11.
    """
    action_upper = action.upper()
    # rosservice call via l'overlay PAL (gallium).
    # stop : champ "app"         → "{app: head_manager}"
    # start : champs "app"+"args" → "{app: head_manager, args: ''}"
    if action == "stop":
        yaml_args = f"{{app: {name}}}"
    else:
        yaml_args = f"{{app: {name}, args: ''}}"
    cmd = (
        f"bash -c 'source /opt/pal/gallium/setup.bash && "
        f"rosservice call /pal_startup_control/{action} \"{yaml_args}\"'"
    )
    try:
        out, err = client.execute_command(cmd)
        combined = ((out or "") + (err or "")).strip()
        if "error" in combined.lower() or "traceback" in combined.lower():
            print(f"[head_manager] PAL_STARTUP:{action_upper}:{name}:FAILED:{combined}")
        else:
            print(f"[head_manager] PAL_STARTUP:{action_upper}:{name}:ok")
    except Exception as exc:
        print(f"[head_manager] pal_startup {action} failed (non-fatal): {exc}")


# =============================================================================
# Head manager — context manager pour la séquence set_head_tilt + capture
# =============================================================================

@contextmanager
def head_capture_context(client, tilt_rad: float, pan_rad: float = 0.0):
    """
    Context manager : désactive /pal_head_manager, commande la tête, puis
    réactive le manager après la capture (même en cas d'exception).

    Usage :
        with head_capture_context(client, tilt_rad):
            result = capture_and_integrate(...)

    Séquence interne :
        1. disable_head_manager   → /pal_head_manager ne reprend plus le contrôle
        2. set_head_tilt          → commande les joints tête
        3. yield                  → la capture se déroule
        4. [finally] enable + log → /pal_head_manager relancé, message confirmant la photo
    """
    # On exécute le rosservice call via un script Python sur le robot,
    # où pal_startup_msgs est disponible (contrairement au Mac).
    # NE PAS utiliser rosnode kill : PAL ne redémarre pas les nœuds tués.
    _pal_startup_call(client, "stop", "head_manager")

    set_head_tilt(client, tilt_rad, pan_rad)

    try:
        yield
        print("[Scanner] Photo prise — retour tête position neutre.")
    finally:
        set_head_tilt(client, 0.0, 0.0)
        _pal_startup_call(client, "start", "head_manager")


# =============================================================================
# MagicianTiagoBridge — point d'entrée unique pour la boucle MAGICIAN
# =============================================================================

class MagicianTiagoBridge:
    """
    Pont entre le planificateur MAGICIAN et le robot TIAGo.

    Agrège les Maillons 1 et 2 en un point d'entrée unique utilisable par la
    boucle d'exploration autonome.  À chaque itération de la boucle MAGICIAN :

        1. MAGICIAN produit une pose 5D [X, Y, Z, elev, azim].
        2. convert_goal() traduit cette pose en commandes TIAGo (Maillon 2).
        3. execute_goal() navigue vers la cible (Maillon 1) puis oriente la
           tête (Maillon 2 option A).
        4. Le caller (boucle principale) capture RGBD + pose, intègre dans
           TSDF, met à jour la carte, relance MAGICIAN. (Maillons 3-5)

    Usage minimal :
        bridge = MagicianTiagoBridge(client)
        for pose in magician_poses:
            ok = bridge.execute_goal(pose)
            if not ok:
                continue  # essayer le goal suivant dans la liste beam search
            rgb, depth, tf_pose = capture_rgbd_with_pose_fk(...)
            tsdf.integrate(...)
    """

    def __init__(
        self,
        client,
        navigation_timeout_s: int = DEFAULT_NAVIGATION_TIMEOUT_S,
        axis_convention: str = AXIS_CONVENTION,
    ) -> None:
        """
        Args:
            client               : TiagoClient avec connexion SSH active.
            navigation_timeout_s : Timeout navigate_to (secondes).
            axis_convention      : 'ZX' ou 'XZ' — voir AXIS_CONVENTION.
        """
        self.client = client
        self.navigation_timeout_s = navigation_timeout_s
        self.axis_convention = axis_convention
        self.last_goal: Optional[TiagoGoal] = None

    def convert_goal(
        self,
        magician_pose: Tuple[float, float, float, float, float],
    ) -> TiagoGoal:
        """
        Convertit une pose MAGICIAN en commandes TIAGo (pur calcul, sans I/O).

        Args:
            magician_pose : (X, Y, Z, elev_deg, azim_deg) en unités MAGICIAN.

        Returns:
            TiagoGoal prêt à inspecter ou à passer à execute_goal.
        """
        return magician_goal_to_tiago(magician_pose, self.axis_convention)

    def execute_goal(
        self,
        magician_pose: Tuple[float, float, float, float, float],
        set_head: bool = True,
    ) -> bool:
        """
        Convertit et exécute un goal MAGICIAN sur TIAGo.

        Séquence :
          1. Conversion de la pose 5D (Maillon 2).
          2. Navigation vers (x_ros, y_ros, θ) via MoveBase (Maillon 1).
          3. Si set_head=True : commande head_2_joint après l'arrêt complet
             du robot (évite de capturer pendant le mouvement).

        Si la navigation échoue (obstacle, timeout, goal inaccessible), False
        est retourné immédiatement sans commande de tête.  La boucle MAGICIAN
        doit alors essayer le goal suivant dans la liste beam search.

        Args:
            magician_pose : (X, Y, Z, elev_deg, azim_deg) en unités MAGICIAN.
            set_head      : Si False, seule la navigation est effectuée.
                            Utile pour tester Maillon 1 indépendamment.

        Returns:
            True  si navigation SUCCEEDED (et tête commandée sans erreur).
            False si navigation échouée.
        """
        goal = self.convert_goal(magician_pose)
        self.last_goal = goal
        print(f"[MagicianBridge] Goal converti : {goal}")

        nav_ok = navigate_to(
            self.client,
            goal.x_ros, goal.y_ros, goal.theta_ros,
            timeout_s=self.navigation_timeout_s,
        )
        if not nav_ok:
            print("[MagicianBridge] Navigation échouée — goal abandonné.")
            return False

        return True


# =============================================================================
# Demo / test — appelable depuis le REPL de main.py (commande 'm2_demo')
# =============================================================================

def run_magician_bridge_demo(client=None) -> None:
    """
    Affiche la conversion Maillon 2 pour plusieurs poses MAGICIAN fictives.

    Si un client SSH actif est fourni, effectue également un test de navigation
    vers la première pose convertie (attention : TIAGo bougera réellement).

    Args:
        client : TiagoClient actif (optionnel). Si None, seule la conversion
                 est affichée, sans navigation.
    """
    print("=" * 60)
    print("MAILLON 2 — Conversion goal MAGICIAN → TIAGo")
    print("=" * 60)
    print(f"  AXIS_CONVENTION      = '{AXIS_CONVENTION}'  (⚠️  à confirmer)")
    print(f"  SCENE_SCALE_FACTOR   = {SCENE_SCALE_FACTOR}")
    print(f"  CAMERA_OFFSET_X_M    = {CAMERA_OFFSET_X_M} m  (⚠️  à mesurer)")
    print(f"  CAMERA_OFFSET_Y_M    = {CAMERA_OFFSET_Y_M} m  (⚠️  à mesurer)")
    print(f"  HEAD_TILT_SIGN       = {HEAD_TILT_SIGN}  (⚠️  à confirmer)")
    print()

    test_poses = [
        (10.0,  12.0,  15.0,  0.0,   0.0),   # devant, caméra horizontale
        (10.0,  12.0,  15.0, 15.0,  45.0),   # regard vers le bas, azimut 45°
        ( 5.0,   8.0,  20.0, 30.0, 180.0),   # demi-tour, forte inclinaison
    ]
    print(f"  {'Pose MAGICIAN (X,Y,Z,elev,azim)':<38} → {'x_ros':>7} {'y_ros':>7} {'θ°':>6} {'tilt°':>7}")
    print("  " + "-" * 72)
    for pose in test_poses:
        goal = magician_goal_to_tiago(pose)
        print(
            f"  {str(pose):<38} → "
            f"{goal.x_ros:>7.3f} "
            f"{goal.y_ros:>7.3f} "
            f"{math.degrees(goal.theta_ros):>6.1f}° "
            f"{math.degrees(goal.head_tilt_rad):>6.1f}°"
        )
    print()

    if client is not None:
        first_pose = test_poses[0]
        goal = magician_goal_to_tiago(first_pose)
        print(f"  Client SSH fourni — test de navigation vers {goal}")
        print("  ⚠️  Le robot va bouger ! Appuyer sur Ctrl-C pour annuler.")
        try:
            bridge = MagicianTiagoBridge(client)
            ok = bridge.execute_goal(first_pose)
            print(f"  Résultat : {'SUCCESS' if ok else 'FAILED'}")
        except KeyboardInterrupt:
            print("  Annulé par l'utilisateur.")
    else:
        print("  (Pas de client SSH — simulation de la conversion uniquement.)")
        print("  Pour tester avec TIAGo : run_magician_bridge_demo(client)")
    print("=" * 60)
