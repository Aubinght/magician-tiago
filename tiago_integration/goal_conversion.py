"""
Maillon 2 — Conversion d'un goal MAGICIAN en commandes TIAGo.

Entrée  : pose 5D MAGICIAN [X, Y, Z, elev_deg, azim_deg] (unités internes)
Sortie  : (x_ros, y_ros, theta)  pour navigate_to()     — Maillon 1
          (head_tilt, head_pan)  pour la tête TIAGo

Conventions et décisions d'architecture : voir CONVENTIONS.md et
TIAGO_INTEGRATION.md Maillon 2.

# created : 10/05/2026
# last updated : 10/05/2026 by @aubin
"""

import math
import torch


# ──────────────────────────────────────────────────────────────────────────────
# Constantes de calibration — à renseigner après mesures sur TIAGo
# Voir TIAGO_INTEGRATION.md Maillon 2 — "Mesures manquantes"
# ──────────────────────────────────────────────────────────────────────────────

# Quel axe horizontal de MAGICIAN correspond à l'axe x du frame map ROS ?
#   'z' → MAGICIAN z ↔ ROS x  (azim=0° donne theta=0)
#   'x' → MAGICIAN x ↔ ROS x  (azim=0° donne theta=90°)
# Mesure : déplacer TIAGo de +1 m en x ROS, observer quel composant de
#          X_cam (MAGICIAN) augmente. Voir CONVENTIONS.md.
MAGICIAN_FORWARD_AXIS = None   # TODO : régler à 'z' ou 'x' après calibration

# Hauteur de xtion_depth_optical_frame au-dessus du sol (mètres),
# tête en position neutre, robot sur sol plat.
# Mesure : tf echo /map /xtion_depth_optical_frame → composante z
CAMERA_HEIGHT_M = None         # TODO : ex. 1.22

# Offset de la caméra par rapport au centre de base_footprint (mètres).
# Mesure : tf echo /base_footprint /xtion_depth_optical_frame → x, y
CAMERA_OFFSET_X_M = None       # TODO : ex. 0.10
CAMERA_OFFSET_Y_M = None       # TODO : ex. 0.00

# Signe de head_2_joint : +1 si valeur positive = tête monte, -1 si tête descend.
# Mesure : envoyer head_2_joint = +0.3 rad, observer la direction du mouvement.
HEAD_TILT_SIGN = None          # TODO : +1 ou -1

# Limites articulaires de la tête TIAGo (radians) — à vérifier sur le robot réel.
HEAD_PAN_MIN  = -1.24   # head_1_joint ≈ ±71°
HEAD_PAN_MAX  =  1.24
HEAD_TILT_MIN = -0.98   # head_2_joint ≈ -56° / +45°
HEAD_TILT_MAX =  0.79


# ──────────────────────────────────────────────────────────────────────────────

def _check_calibration():
    """Lève une erreur explicite si des constantes de calibration ne sont pas renseignées."""
    missing = [
        name for name, val in [
            ('MAGICIAN_FORWARD_AXIS', MAGICIAN_FORWARD_AXIS),
            ('CAMERA_HEIGHT_M',       CAMERA_HEIGHT_M),
            ('CAMERA_OFFSET_X_M',     CAMERA_OFFSET_X_M),
            ('CAMERA_OFFSET_Y_M',     CAMERA_OFFSET_Y_M),
            ('HEAD_TILT_SIGN',        HEAD_TILT_SIGN),
        ] if val is None
    ]
    if missing:
        raise RuntimeError(
            f"Constantes de calibration non renseignées : {missing}.\n"
            "Effectuer les mesures sur TIAGo puis remplir les constantes en tête de "
            "goal_conversion.py. Voir TIAGO_INTEGRATION.md Maillon 2."
        )


def magician_goal_to_tiago(pose, scene_scale_factor=10.0):
    """
    Convertit une pose caméra MAGICIAN en commandes de navigation et de tête pour TIAGo.

    Stratégie retenue (Option A, v1) :
    - La base pointe toujours dans la direction de l'azimut MAGICIAN.
    - La tête fait uniquement le tilt (head_2_joint). head_1_joint = 0.

    Args:
        pose: tenseur ou tableau de shape (5,) contenant
              [X, Y, Z, elev_deg, azim_deg] en unités internes MAGICIAN.
        scene_scale_factor: facteur d'échelle interne MAGICIAN (défaut 10.0).

    Returns:
        dict avec les clés :
            x_ros     (float) — goal x de la base dans le frame map ROS (mètres)
            y_ros     (float) — goal y de la base dans le frame map ROS (mètres)
            theta     (float) — yaw de la base en radians (convention ROS, dans [-π, π])
            head_tilt (float) — head_2_joint en radians (clampé aux limites)
            head_pan  (float) — head_1_joint en radians (= 0.0)

    Raises:
        RuntimeError: si une constante de calibration n'est pas encore renseignée.
    """
    _check_calibration()

    if torch.is_tensor(pose):
        pose = pose.detach().cpu().numpy()

    X, Y, Z, elev_deg, azim_deg = (
        float(pose[0]), float(pose[1]), float(pose[2]),
        float(pose[3]), float(pose[4]),
    )

    # ── 1. Position caméra en mètres (Y ignoré : hauteur physique fixe) ──────
    s = scene_scale_factor
    X_m = X / s
    Z_m = Z / s

    # ── 2. Axes MAGICIAN → frame map ROS ─────────────────────────────────────
    # azim=0 dans MAGICIAN = regard vers +z MAGICIAN (voir CONVENTIONS.md).
    # La formule theta et l'ordre x/y dépendent de la calibration axe horizontal.
    if MAGICIAN_FORWARD_AXIS == 'z':
        # MAGICIAN z ↔ ROS x : azim=0 → regard +z MAGICIAN → regard +x ROS → theta=0
        x_cam = Z_m
        y_cam = X_m
        theta = math.radians(azim_deg)
    else:
        # MAGICIAN x ↔ ROS x : azim=0 → regard +z MAGICIAN → regard +y ROS → theta=90°
        x_cam = X_m
        y_cam = Z_m
        theta = math.radians(90.0 - azim_deg)

    # Normaliser theta dans [-π, π] (convention ROS)
    theta = (theta + math.pi) % (2 * math.pi) - math.pi

    # ── 3. Correction offset caméra-base ─────────────────────────────────────
    # La caméra doit arriver en (x_cam, y_cam) dans le frame map.
    # Le centre de la base est décalé par l'offset de la caméra, tourné par theta.
    x_ros = x_cam - (math.cos(theta) * CAMERA_OFFSET_X_M
                     - math.sin(theta) * CAMERA_OFFSET_Y_M)
    y_ros = y_cam - (math.sin(theta) * CAMERA_OFFSET_X_M
                     + math.cos(theta) * CAMERA_OFFSET_Y_M)

    # ── 4. Tête ───────────────────────────────────────────────────────────────
    # Option A : base pointe vers azimut → head_1_joint = 0
    # head_2_joint proportionnel à l'élévation MAGICIAN
    head_pan = 0.0
    head_tilt = HEAD_TILT_SIGN * math.radians(elev_deg)
    head_tilt = max(HEAD_TILT_MIN, min(HEAD_TILT_MAX, head_tilt))

    return {
        'x_ros':     x_ros,
        'y_ros':     y_ros,
        'theta':     theta,
        'head_tilt': head_tilt,
        'head_pan':  head_pan,
    }


def tiago_initial_pose_to_magician(x_ros, y_ros, theta_ros,
                                   scene_scale_factor=10.0):
    """
    Inverse de magician_goal_to_tiago — convertit la pose initiale réelle de TIAGo
    en pose MAGICIAN pour initialiser la caméra virtuelle au bon endroit.

    Utilisé au démarrage de la session pour aligner l'espace scène MAGICIAN
    avec la position réelle du robot (lue depuis RTAB-Map via TF).

    Args:
        x_ros, y_ros : position de base_footprint dans le frame map (mètres).
        theta_ros    : yaw du robot dans le frame map (radians).
        scene_scale_factor: facteur d'échelle MAGICIAN (défaut 10.0).

    Returns:
        dict avec les clés :
            X, Y, Z     (float) — position caméra en unités internes MAGICIAN
            elev_deg    (float) — élévation initiale (0° = regard horizontal)
            azim_deg    (float) — azimut en degrés MAGICIAN
    """
    _check_calibration()

    s = scene_scale_factor

    # Position caméra = position base + offset caméra tourné par theta
    x_cam = x_ros + (math.cos(theta_ros) * CAMERA_OFFSET_X_M
                     - math.sin(theta_ros) * CAMERA_OFFSET_Y_M)
    y_cam = y_ros + (math.sin(theta_ros) * CAMERA_OFFSET_X_M
                     + math.cos(theta_ros) * CAMERA_OFFSET_Y_M)

    # Hauteur caméra en unités MAGICIAN
    Y_magician = CAMERA_HEIGHT_M * s

    if MAGICIAN_FORWARD_AXIS == 'z':
        X_magician = y_cam * s
        Z_magician = x_cam * s
        azim_deg   = math.degrees(theta_ros)
    else:
        X_magician = x_cam * s
        Z_magician = y_cam * s
        azim_deg   = 90.0 - math.degrees(theta_ros)

    # Normaliser azim_deg dans [0°, 360°)
    azim_deg = azim_deg % 360.0

    return {
        'X':        X_magician,
        'Y':        Y_magician,
        'Z':        Z_magician,
        'elev_deg': 0.0,
        'azim_deg': azim_deg,
    }
