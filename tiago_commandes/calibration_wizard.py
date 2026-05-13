#!/usr/bin/env python3
"""
calibration_wizard.py
=====================
Wizard interactif de calibration des constantes de magician_bridge.py.
À exécuter depuis le PC, TIAGo connecté en SSH + ROS actif.

Usage :
    python3 tiago_commandes/calibration_wizard.py
    python3 tiago_commandes/calibration_wizard.py --host 10.68.0.1 --password <robot-password>
"""

from __future__ import annotations

import argparse
import getpass
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiago_controller.client import TiagoClient
from magician_bridge import (
    AXIS_CONVENTION,
    CAMERA_HEIGHT_M,
    CAMERA_OFFSET_X_M,
    CAMERA_OFFSET_Y_M,
    HEAD_TILT_SIGN,
    navigate_to,
    set_head_tilt,
)

# Valeurs en vigueur au lancement (pour afficher le delta dans le bilan)
_OLD = {
    "AXIS_CONVENTION":   AXIS_CONVENTION,
    "CAMERA_HEIGHT_M":   CAMERA_HEIGHT_M,
    "CAMERA_OFFSET_X_M": CAMERA_OFFSET_X_M,
    "CAMERA_OFFSET_Y_M": CAMERA_OFFSET_Y_M,
    "HEAD_TILT_SIGN":    HEAD_TILT_SIGN,
}

# ─────────────────────────────────────────────────────────────────────────────
# Helpers CLI
# ─────────────────────────────────────────────────────────────────────────────

def _sep(c="=", n=62):
    print(c * n)

def _section(title):
    print()
    _sep()
    print(f"  {title}")
    _sep()

def _step(n, title):
    print()
    print(f"  ÉTAPE {n} — {title}")
    _sep("-", 62)

def _info(msg):
    print(f"  → {msg}")

def _warn(msg):
    print(f"  /!\\ {msg}")

def _ask(prompt, valid=None, default=None):
    while True:
        suffix = f" [{default}]" if default is not None else ""
        answer = input(f"\n  {prompt}{suffix}\n  > ").strip()
        if not answer and default is not None:
            return str(default)
        if valid is None:
            return answer
        if answer in valid:
            return answer
        print(f"  Choix invalide. Options : {', '.join(valid)}")

def _ask_float(prompt, default=None):
    while True:
        raw = _ask(prompt, default=str(default) if default is not None else None)
        try:
            return float(raw)
        except ValueError:
            print("  Entrer un nombre (ex: 1.18 ou -0.05)")

def _confirm(prompt="Continuer ?"):
    rep = _ask(f"{prompt} (o/n)", valid=["o", "n", "oui", "non", "y", "yes", "no"], default="o")
    return rep in ("o", "oui", "y", "yes")

# ─────────────────────────────────────────────────────────────────────────────
# Helpers ROS via SSH
# ─────────────────────────────────────────────────────────────────────────────

def _run_remote(client: TiagoClient, script: str, remote_path: str, timeout: int = 8):
    with client.sftp.file(remote_path, "w") as f:
        f.write(script)
    return client.execute_command(f"timeout {timeout} python3 {remote_path}")


def _get_camera_tf(client: TiagoClient):
    """Lit /base_footprint → /xtion_depth_optical_frame. Retourne dict ou None."""
    script = (
        "import json, rospy, tf\n"
        "rospy.init_node('calib_tf', anonymous=True, disable_signals=True)\n"
        "l = tf.TransformListener()\n"
        "rospy.sleep(2.0)\n"
        "try:\n"
        "    t, _ = l.lookupTransform('/base_footprint', '/xtion_depth_optical_frame', rospy.Time(0))\n"
        "    print('TF_OK:' + json.dumps({'x': round(t[0], 4), 'y': round(t[1], 4), 'z': round(t[2], 4)}))\n"
        "except Exception as e:\n"
        "    print('TF_ERR:' + str(e))\n"
    )
    out, err = _run_remote(client, script, "/tmp/calib_tf.py")
    for line in (out or "").splitlines():
        if line.startswith("TF_OK:"):
            return json.loads(line[6:])
    _warn(f"TF non disponible : {err[:150] if err else 'pas de stderr'}")
    return None


def _get_robot_pose(client: TiagoClient):
    """Lit /map → /base_footprint. Retourne dict{x, y, yaw} ou None."""
    script = (
        "import json, rospy, tf\n"
        "rospy.init_node('calib_pose', anonymous=True, disable_signals=True)\n"
        "l = tf.TransformListener()\n"
        "rospy.sleep(2.0)\n"
        "try:\n"
        "    t, r = l.lookupTransform('/map', '/base_footprint', rospy.Time(0))\n"
        "    euler = tf.transformations.euler_from_quaternion(r)\n"
        "    print('POSE_OK:' + json.dumps({'x': round(t[0], 4), 'y': round(t[1], 4), 'yaw': round(euler[2], 4)}))\n"
        "except Exception as e:\n"
        "    print('POSE_ERR:' + str(e))\n"
    )
    out, err = _run_remote(client, script, "/tmp/calib_pose.py")
    for line in (out or "").splitlines():
        if line.startswith("POSE_OK:"):
            return json.loads(line[8:])
    _warn(f"Pose non disponible : {err[:150] if err else 'pas de stderr'}")
    return None

# ─────────────────────────────────────────────────────────────────────────────
# Étapes de calibration
# ─────────────────────────────────────────────────────────────────────────────

def step_camera_tf(client: TiagoClient) -> dict:
    """Étape 1 — Offsets caméra via TF."""
    _step(1, "Offsets de la caméra (TF automatique)")
    print()
    print("  Lecture de /base_footprint → /xtion_depth_optical_frame ...")
    tf_data = _get_camera_tf(client)

    if tf_data:
        _info(f"TF lu : x={tf_data['x']:.4f} m,  y={tf_data['y']:.4f} m,  z={tf_data['z']:.4f} m")
        print()
        print("  Correspondance :")
        print(f"    CAMERA_HEIGHT_M    ← z  =  {tf_data['z']:.4f} m   (actuel : {CAMERA_HEIGHT_M})")
        print(f"    CAMERA_OFFSET_X_M  ← x  =  {tf_data['x']:.4f} m   (actuel : {CAMERA_OFFSET_X_M})")
        print(f"    CAMERA_OFFSET_Y_M  ← y  =  {tf_data['y']:.4f} m   (actuel : {CAMERA_OFFSET_Y_M})")
        print()
        if _confirm("Utiliser ces valeurs TF ?"):
            return {
                "CAMERA_HEIGHT_M":   tf_data["z"],
                "CAMERA_OFFSET_X_M": tf_data["x"],
                "CAMERA_OFFSET_Y_M": tf_data["y"],
            }
    else:
        _warn("TF non disponible — saisie manuelle.")
        print()
        print("  Commande pour mesurer manuellement :")
        print("    rosrun tf tf_echo /base_footprint /xtion_depth_optical_frame")

    print()
    height   = _ask_float("CAMERA_HEIGHT_M   (= z, tête en position neutre)", default=CAMERA_HEIGHT_M)
    offset_x = _ask_float("CAMERA_OFFSET_X_M (= x, positif = caméra devant la base)", default=CAMERA_OFFSET_X_M)
    offset_y = _ask_float("CAMERA_OFFSET_Y_M (= y, positif = caméra à gauche de la base)", default=CAMERA_OFFSET_Y_M)
    return {
        "CAMERA_HEIGHT_M":   height,
        "CAMERA_OFFSET_X_M": offset_x,
        "CAMERA_OFFSET_Y_M": offset_y,
    }


def step_head_tilt(client: TiagoClient) -> dict:
    """Étape 2 — Signe de HEAD_TILT_SIGN."""
    _step(2, "Signe du head_tilt (head_2_joint)")
    print()
    print("  La tête va recevoir une commande de +0.3 rad sur head_2_joint.")
    print("  Observer si la tête s'incline vers le SOL ou vers le PLAFOND.")
    print(f"  Valeur actuelle : HEAD_TILT_SIGN = {HEAD_TILT_SIGN}")
    print()

    if not _confirm("Envoyer +0.3 rad sur la tête ?"):
        val = int(_ask_float("HEAD_TILT_SIGN manuellement (+1 ou -1)", default=HEAD_TILT_SIGN))
        return {"HEAD_TILT_SIGN": val}

    _info("Envoi commande tête +0.3 rad ...")
    set_head_tilt(client, 0.3)

    rep = _ask(
        "La tête s'est inclinée vers le SOL (bas) ou le PLAFOND (haut) ?",
        valid=["bas", "b", "haut", "h"],
    )
    # Pour TIAGo PAL : head_2_joint positif = tête vers le bas
    # Si +0.3 → bas : signe est déjà bon (+1)
    # Si +0.3 → haut : il faut inverser (-1)
    sign = +1 if rep in ("bas", "b") else -1
    _info(f"HEAD_TILT_SIGN = {sign}")

    _info("Remise de la tête en position neutre (0.0 rad) ...")
    set_head_tilt(client, 0.0)

    return {"HEAD_TILT_SIGN": sign}


def step_goto_and_axis(client: TiagoClient) -> dict:
    """Étape 3 — Précision go_to + convention d'axes MAGICIAN ↔ ROS."""
    _step(3, "Précision go_to & convention d'axes")
    print()
    print("  Le robot va naviguer +0.5 m dans la direction x_ROS (frame /map).")
    print("  Vous devrez ensuite :")
    print("    a) mesurer la distance réelle parcourue au mètre ruban")
    print("    b) indiquer si le déplacement longe la LONGUEUR ou la LARGEUR de la pièce")
    print()
    print("  Rappel des axes MAGICIAN :")
    print("    Z_mag = longueur de la pièce (murs longs)")
    print("    X_mag = largeur de la pièce  (murs courts)")
    print()
    print("    'ZX' : Z_mag → x_ROS,  X_mag → y_ROS")
    print("    'XZ' : X_mag → x_ROS,  Z_mag → y_ROS")
    print()

    _info("Lecture de la pose courante ...")
    pose0 = _get_robot_pose(client)

    if pose0 is None:
        _warn("Impossible de lire la pose dans /map.")
        convention = _ask(
            "AXIS_CONVENTION à utiliser ('ZX' ou 'XZ') ?",
            valid=["ZX", "XZ"],
            default=AXIS_CONVENTION,
        )
        return {"AXIS_CONVENTION": convention, "_goto_error_cm": None}

    print(f"  Pose initiale : x={pose0['x']:.3f} m,  y={pose0['y']:.3f} m,  yaw={math.degrees(pose0['yaw']):.1f}°")
    print()
    print("  Vérifiez que la zone +0.5 m devant le robot (direction x_ROS) est libre.")

    if not _confirm("Naviguer +0.5 m en x_ROS ?"):
        convention = _ask(
            "AXIS_CONVENTION ('ZX' ou 'XZ') ?",
            valid=["ZX", "XZ"],
            default=AXIS_CONVENTION,
        )
        return {"AXIS_CONVENTION": convention, "_goto_error_cm": None}

    target_x = round(pose0["x"] + 0.5, 4)
    target_y = pose0["y"]
    target_yaw = pose0["yaw"]

    _info(f"Navigation vers x={target_x:.3f} m,  y={target_y:.3f} m ...")
    ok = navigate_to(client, target_x, target_y, target_yaw, timeout_s=60)

    if not ok:
        _warn("Navigation échouée. Vérifiez l'environnement et MoveBase.")
        convention = _ask(
            "AXIS_CONVENTION ('ZX' ou 'XZ') ?",
            valid=["ZX", "XZ"],
            default=AXIS_CONVENTION,
        )
        return {"AXIS_CONVENTION": convention, "_goto_error_cm": None}

    _info("Lecture de la nouvelle pose ...")
    pose1 = _get_robot_pose(client)
    if pose1:
        dx = (pose1["x"] - pose0["x"]) * 100
        dy = (pose1["y"] - pose0["y"]) * 100
        dist_ros = math.hypot(dx, dy)
        print(f"  Déplacement ROS : Δx={dx:.1f} cm,  Δy={dy:.1f} cm  → distance totale ≈ {dist_ros:.1f} cm (cible : 50.0 cm)")

    # --- Mesure physique -------------------------------------------------
    print()
    dist_cm = _ask_float(
        "Distance réelle mesurée au mètre ruban (cm) ?\n  (Entrer 0 si pas de ruban)",
        default=50.0,
    )
    error_cm = None
    if dist_cm > 0:
        error_cm = abs(dist_cm - 50.0)
        if error_cm >= 10:
            _warn(
                f"Erreur {error_cm:.1f} cm sur 50 cm → les corrections Colored ICP de ~15 cm "
                "sont probablement LÉGITIMES (pas des divergences)."
            )
        elif error_cm >= 3:
            _info(f"Erreur {error_cm:.1f} cm → acceptable. ICP à vérifier au cas par cas.")
        else:
            _info(f"Erreur {error_cm:.1f} cm → go_to très précis. Corrections ICP de 15 cm = divergences.")

    # --- Convention d'axes -----------------------------------------------
    print()
    print("  Le robot vient de se déplacer de +0.5 m en x_ROS.")
    rep = _ask(
        "Ce déplacement longe-t-il la LONGUEUR de la pièce (murs longs)\n"
        "  ou la LARGEUR (murs courts) ?\n"
        "  (longueur / largeur)",
        valid=["longueur", "l", "largeur", "la"],
    )
    along_length = rep in ("longueur", "l")
    # Si x_ROS = longueur = Z_mag → 'ZX' ; si x_ROS = largeur = X_mag → 'XZ'
    convention = "ZX" if along_length else "XZ"
    _info(
        f"AXIS_CONVENTION = '{convention}'  "
        f"({'Z_mag→x_ROS, X_mag→y_ROS' if convention == 'ZX' else 'X_mag→x_ROS, Z_mag→y_ROS'})"
    )

    # --- Retour à la position initiale ------------------------------------
    print()
    if _confirm("Revenir à la position initiale ?"):
        _info(f"Retour vers x={pose0['x']:.3f} m,  y={pose0['y']:.3f} m ...")
        navigate_to(client, pose0["x"], pose0["y"], pose0["yaw"], timeout_s=60)

    return {"AXIS_CONVENTION": convention, "_goto_error_cm": error_cm}

# ─────────────────────────────────────────────────────────────────────────────
# Mise à jour de magician_bridge.py
# ─────────────────────────────────────────────────────────────────────────────

_PATTERNS = {
    "AXIS_CONVENTION":   r"AXIS_CONVENTION: str = '[^']*'",
    "CAMERA_HEIGHT_M":   r"CAMERA_HEIGHT_M: float = [-0-9.]+",
    "CAMERA_OFFSET_X_M": r"CAMERA_OFFSET_X_M: float = [-0-9.]+",
    "CAMERA_OFFSET_Y_M": r"CAMERA_OFFSET_Y_M: float = [-0-9.]+",
    "HEAD_TILT_SIGN":    r"HEAD_TILT_SIGN: int = [-0-9]+",
}

_REPLACEMENTS = {
    "AXIS_CONVENTION":   lambda v: f"AXIS_CONVENTION: str = '{v}'",
    "CAMERA_HEIGHT_M":   lambda v: f"CAMERA_HEIGHT_M: float = {float(v):.4f}",
    "CAMERA_OFFSET_X_M": lambda v: f"CAMERA_OFFSET_X_M: float = {float(v):.4f}",
    "CAMERA_OFFSET_Y_M": lambda v: f"CAMERA_OFFSET_Y_M: float = {float(v):.4f}",
    "HEAD_TILT_SIGN":    lambda v: f"HEAD_TILT_SIGN: int = {int(v)}",
}


def patch_magician_bridge(values: dict) -> None:
    bridge_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "magician_bridge.py")
    with open(bridge_path, "r") as f:
        content = f.read()

    for key, val in values.items():
        if key not in _PATTERNS or val is None:
            continue
        new_content, n = re.subn(_PATTERNS[key], _REPLACEMENTS[key](val), content)
        if n == 0:
            _warn(f"Pattern non trouvé pour {key} — ignoré")
        else:
            content = new_content
            _info(f"{key} = {val}")

    with open(bridge_path, "w") as f:
        f.write(content)

# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Wizard de calibration TIAGo-MAGICIAN")
    parser.add_argument("--host",     default="10.68.0.1")
    parser.add_argument("--user",     default="pal")
    parser.add_argument("--password", default=None)
    args = parser.parse_args()

    _section("WIZARD DE CALIBRATION — magician_bridge.py")
    print()
    print("  Ce wizard mesure les 5 constantes de calibration en guidant des")
    print("  commandes sur TIAGo et en vous posant des questions.")
    print()
    print("  Prérequis :")
    print("    • TIAGo sous tension, connecté en réseau")
    print("    • ROS actif : roscore + MoveBase + RTAB-Map")
    print("    • Carte AMCL chargée, pose initiale définie dans RViz")
    print("    • Zone libre : au moins 1 m devant le robot (axe x_ROS)")
    print("    • Un mètre ruban à portée (pour l'étape 3)")
    print()

    if not _confirm("Prérequis OK — lancer la calibration ?"):
        print("  Annulé.")
        sys.exit(0)

    # Connexion SSH ──────────────────────────────────────────────────────────
    _section("Connexion SSH à TIAGo")
    password = args.password or getpass.getpass(f"  Mot de passe SSH pour {args.user}@{args.host} : ")
    client = TiagoClient(hostname=args.host, username=args.user, password=password)
    if not client.connect():
        print("  Connexion échouée. Vérifiez l'IP et le mot de passe.")
        sys.exit(1)

    results: dict = {}
    try:
        results.update(step_camera_tf(client))
        results.update(step_head_tilt(client))
        results.update(step_goto_and_axis(client))
    finally:
        client.disconnect()

    # Bilan ──────────────────────────────────────────────────────────────────
    _section("BILAN — Nouvelles valeurs")
    print()
    keys_display = ["AXIS_CONVENTION", "CAMERA_HEIGHT_M", "CAMERA_OFFSET_X_M", "CAMERA_OFFSET_Y_M", "HEAD_TILT_SIGN"]
    changed = False
    for key in keys_display:
        old = _OLD[key]
        new = results.get(key)
        if new is None:
            print(f"  {key:<22} : {str(old):<12} → (inchangé)")
        else:
            marker = " <-- CHANGÉ" if str(new) != str(old) else ""
            print(f"  {key:<22} : {str(old):<12} → {str(new):<12}{marker}")
            if str(new) != str(old):
                changed = True

    error_cm = results.get("_goto_error_cm")
    if error_cm is not None:
        print()
        print(f"  Précision go_to : erreur mesurée = {error_cm:.1f} cm sur 50 cm")

    if not changed:
        print()
        print("  Aucune valeur modifiée par rapport aux valeurs actuelles.")

    # Patch magician_bridge.py ────────────────────────────────────────────────
    constants = {k: v for k, v in results.items() if not k.startswith("_") and v is not None}
    if constants:
        print()
        if _confirm("Mettre à jour magician_bridge.py avec ces valeurs ?"):
            print()
            patch_magician_bridge(constants)
            print()
            _info("magician_bridge.py mis à jour.")
            if any(k in constants for k in ("CAMERA_HEIGHT_M", "AXIS_CONVENTION")):
                print()
                print("  Ces constantes affectent la scène MAGICIAN.")
                print("  Pensez à relancer room_settings_generator.py :")
                print("    python3 tiago_integration/room_settings_generator.py")
        else:
            print("  Aucune modification apportée.")

    print()
    _sep()
    print("  Calibration terminée.")
    _sep()


if __name__ == "__main__":
    main()
