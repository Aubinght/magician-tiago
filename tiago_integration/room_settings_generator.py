"""
room_settings_generator.py — Génération de settings.json et occupied_pose.pt pour TIAGo

Ce script génère les deux fichiers de configuration dont MAGICIAN a besoin pour
fonctionner dans une pièce réelle (sans mesh 3D simulé) :

    data/scenes/tiago_room/settings.json    — bornes 3D + grilles scène/caméra
    data/scenes/tiago_room/occupied_pose.pt — quelles poses caméra sont accessibles

═══════════════════════════════════════════════════════════════════════════════════
COMMENT ADAPTER AU ROBOT RÉEL (checklist à faire avec TIAGo)
═══════════════════════════════════════════════════════════════════════════════════

1. Mesurer les dimensions physiques de la pièce (ROOM_LENGTH_M, ROOM_WIDTH_M)
2. Mesurer la hauteur de caméra via TF (CAMERA_HEIGHT_M)
3. Déterminer le point d'origine commun MAGICIAN/ROS (= position initiale de TIAGo)
4. Confirmer AXIS_CONVENTION (voir magician_bridge.py §TODO)
5. Définir START_POSITIONS : position(s) initiale(s) TIAGo en indices grille caméra
6. Optionnel : raffiner OCCUPIED_POSE depuis le costmap de RTAB-Map

Puis relancer ce script — il écrase les fichiers existants.

═══════════════════════════════════════════════════════════════════════════════════
CONVENTIONS D'AXES MAGICIAN (rappel)
═══════════════════════════════════════════════════════════════════════════════════

MAGICIAN utilise un repère 3D [X_mag, Y_mag, Z_mag] où :
    Y_mag = hauteur verticale
    X_mag, Z_mag = plan horizontal

La correspondance avec le frame ROS 'map' dépend de AXIS_CONVENTION :
    'ZX' : MAGICIAN Z_mag → ROS x,   MAGICIAN X_mag → ROS y
    'XZ' : MAGICIAN X_mag → ROS x,   MAGICIAN Z_mag → ROS y

Pour ce script, on choisit une convention fixe dans les paramètres ci-dessous
et on la documente. La correction se fait en changeant AXIS_CONVENTION.

═══════════════════════════════════════════════════════════════════════════════════
UNITS — IMPORTANT
═══════════════════════════════════════════════════════════════════════════════════

settings.json → x_min/x_max sont en "unités fichier" = MÈTRES PHYSIQUES.
À la lecture par MAGICIAN : valeur_interne = valeur_fichier × scene_scale_factor (10.0).

Donc : si la pièce fait 6m de long, on écrit Z_min=-3.0, Z_max=3.0 dans le JSON.
MAGICIAN multipliera par 10 → [-30, 30] en interne. C'est cohérent avec le mesh.
"""

from __future__ import annotations

import json
import os
import math
from pathlib import Path
from typing import List, Tuple

import torch
import numpy as np


# ═══════════════════════════════════════════════════════════════════════════════
# ⚠️  PARAMÈTRES À ADAPTER À LA PIÈCE RÉELLE
# ═══════════════════════════════════════════════════════════════════════════════
# Toutes les dimensions sont en MÈTRES PHYSIQUES.
# Laisser les valeurs par défaut tant que les mesures ne sont pas faites.

# --- Dimensions physiques de la pièce (mètres) ---
ROOM_LENGTH_M: float = 9.86    # dimension de la pièce dans l'axe Z_mag (longueur)
ROOM_WIDTH_M:  float = 7.43    # dimension de la pièce dans l'axe X_mag (largeur)
ROOM_HEIGHT_M: float = 3.13    # hauteur de la pièce (à re-mesurer si différent)

# Position de départ de TIAGo dans la pièce (mètres depuis les murs)
# Tiago est à l'origine ROS (0,0) — ces mesures définissent l'offset asymétrique.
TIAGO_FROM_LEFT_M:  float = 5.93   # distance au mur gauche (7.43 m) → X_mag positif  (= 7.43 - 1.50 from right)
# → mur droit à -1.50 m (X_mag−, y_ROS−)
TIAGO_FROM_BACK_M:  float = 1.20   # distance au mur derrière → Z_mag négatif = -1.20 m

# Marge de sécurité à partir des murs (mètres) — zone où TIAGo ne navigue pas
WALL_MARGIN_M: float = 0.5

# --- Caméra ---
# TODO : mesurer via : rosrun tf tf_echo /map /xtion_depth_optical_frame  (composante z)
# sh source /opt/pal/gallium/setup.bash && rosrun tf tf_echo /base_footprint /xtion_depth_optical_frame
CAMERA_HEIGHT_M: float = 1.3923   # hauteur de la caméra au-dessus du sol (m)

# Tolérance de hauteur de caméra (±, mètres) pour la grille de poses.
# Faible car la hauteur de TIAGo est pratiquement fixe.
CAMERA_HEIGHT_TOLERANCE_M: float = 0.1

# --- Grille de scène ---
# Nombre de cellules dans chaque dimension de la grille de scène.
# Règle pratique : ~1 cellule par mètre. On choisit des petits entiers.
SCENE_GRID_L: int = 8     # axe X_mag (largeur de la pièce, ~1 cellule/m pour 7.43 m)
SCENE_GRID_W: int = 4     # axe Y_mag (hauteur de la pièce, ~1 cellule/m pour 3.13 m)
SCENE_GRID_H: int = 10    # axe Z_mag (longueur de la pièce, ~1 cellule/m pour 9.66 m)

# Résolution des cellules de scène (mètres, en unités fichier avant ×10).
# 0.05 = 5 cm en interne après ×10. Identique aux scènes de référence.
SCENE_CELL_RESOLUTION: float = 0.05
SCENE_CELL_CAPACITY: int = 1000  # points max par cellule

# --- Grille de poses caméra ---
# Nombre de positions de caméra dans la grille 3D (pose_l × pose_w × pose_h).
CAMERA_POSE_L: int = 22   # axe X_mag (largeur navigable 6.43 m, step ~0.306 m = 30 cm)
CAMERA_POSE_W: int = 2    # axe Y_mag (hauteur) — faible : hauteur presque fixe
CAMERA_POSE_H: int = 29   # axe Z_mag (longueur navigable 8.66 m, step ~0.309 m = 30 cm)

# Nombre d'angles d'élévation (theta/elev) et d'azimut par position.
# pose_n_theta : angles de tilt de tête (ex. 5 = de -30° à +30°)
# pose_n_azim  : directions horizontales (ex. 8 = 8 × 45°)
CAMERA_POSE_N_THETA: int = 5
CAMERA_POSE_N_AZIM: int = 8

# Facteur de contraste pour les images capturées (ajuster après test visuel)
CAMERA_CONTRAST_FACTOR: float = 1.2

# --- Position(s) de départ ---
# Liste de positions initiales exprimées en indices de grille caméra :
# [l_idx, w_idx, h_idx, theta_idx, azim_idx]
# l/w/h : indices dans [0, pose_l-1] × [0, pose_w-1] × [0, pose_h-1]
# theta_idx : indice d'élévation dans [0, pose_n_theta-1]
# azim_idx  : indice d'azimut dans [0, pose_n_azim-1]
# Défaut : origine ROS (0,0), hauteur bas (w=0), horizontal (mid theta), face +Z_mag
# X_mag=0 → index 3  (grille L=22, nav -1.00 à +5.43 m, step=0.306 m → idx3 ≈ -0.08 m)
# Z_mag=0 → index 2  (grille H=29, nav -0.70 à +8.16 m, step=0.316 m → idx2 ≈ -0.07 m)
START_POSITIONS: List[List[int]] = [
    [3, 0, 2, CAMERA_POSE_N_THETA // 2, 0],
]

# --- Ratio de visibilité ---
# En simulation : fraction de la scène visible depuis les positions optimales (< 1.0).
# Pour un déploiement réel sans mesh GT : mettre 1.0 (pas de métrique GT).
VISIBILITY_RATIO: float = 1.0

# --- Convention d'axes ---
# Voir magician_bridge.py §AXIS_CONVENTION.
# Documenté ici pour cohérence — ne change pas la structure du fichier JSON,
# mais est utile pour la correspondance lors du debug.
# TODO : confirmer après calibration physique
AXIS_CONVENTION: str = 'ZX'   # MAGICIAN Z → ROS x,  MAGICIAN X → ROS y

# --- Chemin de sortie ---
OUTPUT_DIR: Path = Path(__file__).parent.parent / "data" / "scenes" / "tiago_room"


# ═══════════════════════════════════════════════════════════════════════════════
# Dérivation des bornes (calcul automatique depuis les paramètres ci-dessus)
# ═══════════════════════════════════════════════════════════════════════════════

def compute_bounds() -> Tuple[dict, dict]:
    """
    Calcule x_min/x_max pour la scène et la caméra depuis les dimensions physiques.

    Modèle asymétrique : Tiago est à l'origine ROS (0,0).
    Les bornes sont déduites de sa position réelle dans la pièce.

    Returns:
        (scene_bounds, camera_bounds) : chacun un dict avec 'x_min' et 'x_max'
        en mètres (unités fichier, avant × scene_scale_factor).
    """
    # Axe X_mag = largeur — asymétrique selon position de TIAGo
    # TIAGO_FROM_LEFT_M  : distance au mur dans le sens X_mag positif
    # ROOM_WIDTH_M - TIAGO_FROM_LEFT_M : distance au mur dans le sens X_mag négatif
    x_mag_neg = -(ROOM_WIDTH_M - TIAGO_FROM_LEFT_M)   # mur côté droit (X_mag -)
    x_mag_pos = TIAGO_FROM_LEFT_M                      # mur côté gauche (X_mag +)

    # Axe Z_mag = longueur — asymétrique selon position de TIAGo
    # TIAGO_FROM_BACK_M  : distance au mur derrière (Z_mag négatif)
    # ROOM_LENGTH_M - TIAGO_FROM_BACK_M : espace devant (Z_mag positif)
    z_mag_neg = -TIAGO_FROM_BACK_M
    z_mag_pos = ROOM_LENGTH_M - TIAGO_FROM_BACK_M

    # Bornes de la scène : toute la pièce (on veut reconstruire les murs aussi)
    scene_x_min = [round(x_mag_neg, 4), 0.0,           round(z_mag_neg, 4)]
    scene_x_max = [round(x_mag_pos, 4), ROOM_HEIGHT_M,  round(z_mag_pos, 4)]

    # Bornes des poses caméra : zone navigable (marges) + hauteur de la caméra
    cam_h_min = round(CAMERA_HEIGHT_M - CAMERA_HEIGHT_TOLERANCE_M, 4)
    cam_h_max = round(CAMERA_HEIGHT_M + CAMERA_HEIGHT_TOLERANCE_M, 4)

    nav_x_min = round(x_mag_neg + WALL_MARGIN_M, 4)
    nav_x_max = round(x_mag_pos - WALL_MARGIN_M, 4)
    nav_z_min = round(z_mag_neg + WALL_MARGIN_M, 4)
    nav_z_max = round(z_mag_pos - WALL_MARGIN_M, 4)

    camera_x_min = [nav_x_min, cam_h_min, nav_z_min]
    camera_x_max = [nav_x_max, cam_h_max, nav_z_max]

    return (
        {"x_min": scene_x_min,  "x_max": scene_x_max},
        {"x_min": camera_x_min, "x_max": camera_x_max},
    )


# ═══════════════════════════════════════════════════════════════════════════════
# Génération de settings.json
# ═══════════════════════════════════════════════════════════════════════════════

def generate_settings_json(output_path: Path) -> dict:
    """
    Construit et écrit le settings.json pour la scène tiago_room.

    Le format est identique aux scènes de référence (bridge, alhambra, etc.).
    Les valeurs sont en mètres (unités fichier) — MAGICIAN les multiplie par
    scene_scale_factor=10 à la lecture.

    Returns:
        Le dict settings pour inspection ou réutilisation.
    """
    scene_bounds, camera_bounds = compute_bounds()

    settings = {
        "scene": {
            "grid_l": SCENE_GRID_L,
            "grid_w": SCENE_GRID_W,
            "grid_h": SCENE_GRID_H,
            "cell_capacity": SCENE_CELL_CAPACITY,
            "cell_resolution": SCENE_CELL_RESOLUTION,
            "x_min": scene_bounds["x_min"],
            "x_max": scene_bounds["x_max"],
            "visibility_ratio": VISIBILITY_RATIO,
        },
        "camera": {
            "pose_l": CAMERA_POSE_L,
            "pose_w": CAMERA_POSE_W,
            "pose_h": CAMERA_POSE_H,
            "pose_n_theta": CAMERA_POSE_N_THETA,
            "pose_n_azim": CAMERA_POSE_N_AZIM,
            "x_min": camera_bounds["x_min"],
            "x_max": camera_bounds["x_max"],
            "start_positions": START_POSITIONS,
            "contrast_factor": CAMERA_CONTRAST_FACTOR,
        },
    }

    output_path.write_text(json.dumps(settings, indent=2))
    return settings


# ═══════════════════════════════════════════════════════════════════════════════
# Génération de occupied_pose.pt
# ═══════════════════════════════════════════════════════════════════════════════

def generate_occupied_pose(output_path: Path) -> dict:
    """
    Génère un occupied_pose.pt avec toutes les poses caméra marquées comme libres.

    Format identique aux scènes de référence :
        X_idx   : (N, 3) int64 — indices [l, w, h] de chaque position
        occupied: (N,)   bool  — True = bloqué par un mur ou obstacle

    Pour l'instant toutes les poses sont marquées False (libres).
    Après déploiement, ce fichier peut être raffiné depuis le costmap RTAB-Map :
    voir tiago_integration/TIAGO_INTEGRATION.md §Maillon 4 / §Optionnel 7.

    Returns:
        Le dict {'X_idx': ..., 'occupied': ...} pour inspection.
    """
    n_positions = CAMERA_POSE_L * CAMERA_POSE_W * CAMERA_POSE_H
    x_idx = torch.zeros((n_positions, 3), dtype=torch.int64)
    idx = 0
    for l in range(CAMERA_POSE_L):
        for w in range(CAMERA_POSE_W):
            for h in range(CAMERA_POSE_H):
                x_idx[idx] = torch.tensor([l, w, h], dtype=torch.int64)
                idx += 1

    occupied = torch.zeros(n_positions, dtype=torch.bool)   # all False = all free

    data = {"X_idx": x_idx, "occupied": occupied}
    torch.save(data, output_path)
    return data


# ═══════════════════════════════════════════════════════════════════════════════
# Affichage du résumé
# ═══════════════════════════════════════════════════════════════════════════════

def _fmt(v) -> str:
    if isinstance(v, float):
        return f"{v:.3f}"
    return str(v)


def print_summary(settings: dict) -> None:
    s = settings["scene"]
    c = settings["camera"]

    n_scene_cells = s["grid_l"] * s["grid_w"] * s["grid_h"]
    n_camera_positions = c["pose_l"] * c["pose_w"] * c["pose_h"]
    n_poses_total = n_camera_positions * c["pose_n_theta"] * c["pose_n_azim"]

    # Dimensions physiques reconstruites
    sx = [s["x_max"][i] - s["x_min"][i] for i in range(3)]   # en mètres (file units)
    cx = [c["x_max"][i] - c["x_min"][i] for i in range(3)]

    print("\n" + "=" * 65)
    print("tiago_room/settings.json  — résumé")
    print("=" * 65)
    print(f"  Dimensions pièce  : {ROOM_WIDTH_M} m × {ROOM_HEIGHT_M} m × {ROOM_LENGTH_M} m "
          f"(X_mag × Y_mag × Z_mag)")
    print(f"  Axe convention    : {AXIS_CONVENTION}  "
          f"({'Z_mag→ROS x,  X_mag→ROS y' if AXIS_CONVENTION=='ZX' else 'X_mag→ROS x,  Z_mag→ROS y'})")
    print()
    print(f"  SCÈNE")
    print(f"    x_min           : {s['x_min']}  (m, × 10 en interne)")
    print(f"    x_max           : {s['x_max']}")
    print(f"    Taille réelle   : {sx[0]:.1f}m × {sx[1]:.1f}m × {sx[2]:.1f}m")
    print(f"    Grille          : {s['grid_l']} × {s['grid_w']} × {s['grid_h']} = {n_scene_cells} cellules")
    print(f"    Résolution cell : {s['cell_resolution']} (= {s['cell_resolution']*100:.0f} cm physique)")
    print()
    print(f"  CAMÉRA")
    print(f"    x_min           : {c['x_min']}  (m, × 10 en interne)")
    print(f"    x_max           : {c['x_max']}")
    print(f"    Hauteur caméra  : {CAMERA_HEIGHT_M:.2f} m ± {CAMERA_HEIGHT_TOLERANCE_M:.2f} m")
    print(f"    Zone navigable  : {cx[0]:.1f}m × {cx[2]:.1f}m (marges: {WALL_MARGIN_M}m)")
    print(f"    Grille          : {c['pose_l']} × {c['pose_w']} × {c['pose_h']} "
          f"= {n_camera_positions} positions")
    print(f"    Angles          : {c['pose_n_theta']} élev × {c['pose_n_azim']} azim")
    print(f"    Total poses     : {n_poses_total:,}")
    print(f"    Start positions : {c['start_positions']}")
    print()
    print(f"  occupied_pose.pt  : {n_camera_positions} entrées, toutes False (libres)")
    print()
    print("  ⚠️  CONSTANTES À METTRE À JOUR AVEC TIAGo :")
    todos = [
        ("ROOM_LENGTH_M, ROOM_WIDTH_M", "dimensions physiques de la pièce"),
        ("CAMERA_HEIGHT_M",             "tf echo /map /xtion_depth_optical_frame (z)"),
        ("START_POSITIONS",             "position initiale TIAGo → indices grille"),
        ("AXIS_CONVENTION",             "calibration physique (voir magician_bridge.py)"),
    ]
    for const, how in todos:
        print(f"    {const:<35} ← {how}")
    print("=" * 65 + "\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Point d'entrée
# ═══════════════════════════════════════════════════════════════════════════════

def run(output_dir: Path = OUTPUT_DIR) -> None:
    """
    Génère settings.json et occupied_pose.pt dans output_dir.
    Crée le répertoire si nécessaire.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    settings_path = output_dir / "settings.json"
    occupied_path = output_dir / "occupied_pose.pt"

    settings = generate_settings_json(settings_path)
    generate_occupied_pose(occupied_path)
    print_summary(settings)

    print(f"  Fichiers écrits dans : {output_dir.resolve()}")
    print(f"    {settings_path.name}")
    print(f"    {occupied_path.name}\n")


if __name__ == "__main__":
    run()
