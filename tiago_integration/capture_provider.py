"""
Capture providers — Maillon 4 de l'intégration MAGICIAN-TIAGo.

Un *capture provider* est tout callable qui respecte le protocole CaptureFn :
    (head_tilt_rad: Optional[float]) -> Optional[CaptureResult]

Il est appelé une fois à la position courante du robot (ou à la position
courante de la trajectoire dans un dry run) et retourne les images + la pose.

Trois implémentations sont fournies :

- RobotCaptureProvider  — production : appelle capture_rgbd_with_pose_fk()
                          sur TIAGo via SSH.
- ScanLogCaptureProvider — test / dry run : rejoue les frames d'un
                           scan_log.json dans l'ordre.

Usage
-----
    # Production
    from tiago_integration.capture_provider import RobotCaptureProvider
    capture_fn = RobotCaptureProvider(client)

    # Dry run
    from tiago_integration.capture_provider import ScanLogCaptureProvider
    capture_fn = ScanLogCaptureProvider('output_scan/13_05_20h40/scan_log.json')

    # Les deux s'utilisent de la même façon :
    result = capture_fn(head_tilt_rad=-0.15)
    if result is not None:
        print(result['translation'], result['depth_path'])
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Protocol, runtime_checkable

try:
    from typing import TypedDict
except ImportError:                      # Python < 3.8 (safety net)
    from typing_extensions import TypedDict


# =============================================================================
# Type de retour canonique
# =============================================================================

class CaptureResult(TypedDict):
    """
    Données retournées par chaque capture provider.

    Clés
    ----
    translation : [x, y, z] — position de la caméra dans le frame 'map' (mètres).
    quaternion  : [qx, qy, qz, qw] — orientation caméra-dans-monde (convention ROS).
    rgb_path    : Chemin absolu vers l'image RGB (JPEG ou PNG).
    depth_path  : Chemin absolu vers la depth PNG uint16 (valeurs en mm).
    head_joints : Angles des joints de tête au moment de la capture, pour audit.
                  {'head_1': rad|None, 'head_2': rad|None}
    pose_source : Origine de la pose — 'fk', 'fallback_zero', ou 'scan_log'.
    """
    translation : List[float]
    quaternion  : List[float]
    rgb_path    : str
    depth_path  : str
    head_joints : Dict[str, Optional[float]]
    pose_source : str


# =============================================================================
# Protocole
# =============================================================================

@runtime_checkable
class CaptureFn(Protocol):
    """
    Contrat que doit respecter tout capture provider.

    Args
    ----
    head_tilt_rad : Consigne pour head_2_joint (radians).  Quand fourni,
                    RobotCaptureProvider attend que la tête soit stable à cet
                    angle avant de déclencher la capture.
                    Ignoré par ScanLogCaptureProvider.
                    Passer None pour sauter le gate de stabilisation (ex : capture
                    initiale avant toute commande de tête).

    Returns
    -------
    CaptureResult si la capture réussit, None en cas d'échec.
    """

    def __call__(
        self,
        head_tilt_rad: Optional[float] = None,
    ) -> Optional[CaptureResult]:
        ...


# =============================================================================
# Intrinsèques caméra
# =============================================================================

@dataclass
class CameraIntrinsics:
    """
    Intrinsèques de la caméra Orbbec Astra S de TIAGo (session MAGICIAN).

    Valeurs vérifiées depuis /xtion/depth/camera_info (2026-05-13).
    Passer une instance personnalisée à compute_magician_trajectory_tiago
    si la caméra ou sa calibration change.

    Méthodes
    --------
    to_open3d() : Retourne un open3d.camera.PinholeCameraIntrinsic équivalent,
                  utilisé par TSDFFusion.integrate().
    """

    fx    : float = 521.82
    fy    : float = 521.83
    cx    : float = 331.75
    cy    : float = 236.73
    width : int   = 640
    height: int   = 480

    def to_open3d(self):
        """Construire un PinholeCameraIntrinsic open3d depuis ces valeurs."""
        import open3d as o3d
        intr = o3d.camera.PinholeCameraIntrinsic()
        intr.set_intrinsics(
            self.width, self.height,
            self.fx, self.fy,
            self.cx, self.cy,
        )
        return intr


# =============================================================================
# Provider production — TIAGo réel
# =============================================================================

class RobotCaptureProvider:
    """
    Capture provider pour le robot TIAGo physique.

    Encapsule capture_rgbd_with_pose_fk() (SSH, sans dépendance ROS locale).
    Transmet head_tilt_rad au gate de stabilisation de tête de cette fonction.

    Args
    ----
    client : TiagoClient avec connexion SSH/SFTP active.
    """

    def __init__(self, client) -> None:
        self._client = client

    def __call__(
        self,
        head_tilt_rad: Optional[float] = None,
    ) -> Optional[CaptureResult]:
        from tiago_commandes.telecommande.capture_rgbd_pose import capture_rgbd_with_pose_fk
        from tiago_commandes.magician_bridge import head_capture_context

        if head_tilt_rad is not None:
            with head_capture_context(self._client, head_tilt_rad):
                result = capture_rgbd_with_pose_fk(self._client, head_tilt_rad=head_tilt_rad)
        else:
            result = capture_rgbd_with_pose_fk(self._client, head_tilt_rad=None)
        if result is None:
            return None
        result.setdefault('head_joints', {'head_1': None, 'head_2': None})
        result.setdefault('pose_source', 'fk')
        return result  # type: ignore[return-value]


# =============================================================================
# Provider dry run — replay depuis scan_log.json
# =============================================================================

class ScanLogCaptureProvider:
    """
    Rejoue les frames d'un scan_log.json dans l'ordre, pour les dry runs.

    Chaque appel à __call__ retourne l'entrée suivante du log.
    head_tilt_rad est accepté mais ignoré (pose et images déjà enregistrées).

    Le scan_log.json est produit par room_scan_manual.py ; il contient un objet
    JSON par frame capturée, avec au minimum les clés translation, quaternion,
    rgb_path, depth_path.  Les chemins relatifs sont résolus par rapport au
    répertoire de travail courant au moment de l'instanciation (= racine repo).

    Args
    ----
    scan_log_path : Chemin vers le scan_log.json à rejouer.
    base_dir      : Répertoire utilisé pour résoudre les chemins relatifs dans
                    le log.  Par défaut : os.getcwd() au moment de la création
                    (= racine du repo quand le script est lancé depuis là).
    loop          : Si True, repart du début quand le log est épuisé.
                    Si False (défaut), retourne None après la dernière frame.

    Exemple
    -------
        provider = ScanLogCaptureProvider(
            'output_scan/13_05_20h40/scan_log.json'
        )
        r0 = provider()   # frame 0
        r1 = provider()   # frame 1
        provider.reset()  # repart du début
    """

    def __init__(
        self,
        scan_log_path: str,
        base_dir: Optional[str] = None,
        loop: bool = False,
    ) -> None:
        scan_log_path = os.path.abspath(scan_log_path)
        with open(scan_log_path) as f:
            self._frames: List[Dict] = json.load(f)
        if not self._frames:
            raise ValueError(f"scan_log.json vide : {scan_log_path}")

        self._base_dir = base_dir or os.getcwd()
        self._loop = loop
        self._idx  = 0

        print(
            f"[ScanLogCaptureProvider] {len(self._frames)} frames chargées "
            f"depuis {scan_log_path}"
        )

    # ------------------------------------------------------------------
    # Interface publique
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._frames)

    def __call__(
        self,
        head_tilt_rad: Optional[float] = None,
    ) -> Optional[CaptureResult]:
        if self._idx >= len(self._frames):
            if self._loop:
                self._idx = 0
            else:
                print(
                    f"[ScanLogCaptureProvider] Plus de frames disponibles "
                    f"({len(self._frames)} frames épuisées)."
                )
                return None

        entry = self._frames[self._idx]
        self._idx += 1

        rgb_path   = self._resolve(entry['rgb_path'])
        depth_path = self._resolve(entry['depth_path'])

        print(
            f"[ScanLogCaptureProvider] Frame {self._idx}/{len(self._frames)} "
            f"— {os.path.basename(rgb_path)}"
        )

        return CaptureResult(
            translation = list(entry['translation']),
            quaternion  = list(entry['quaternion']),
            rgb_path    = rgb_path,
            depth_path  = depth_path,
            head_joints = entry.get(
                'head_joints', {'head_1': None, 'head_2': None}
            ),
            pose_source = 'scan_log',
        )

    def reset(self) -> None:
        """Relancer le replay depuis la frame 0."""
        self._idx = 0

    @property
    def current_index(self) -> int:
        """Index de la prochaine frame à retourner (0-based)."""
        return self._idx

    # ------------------------------------------------------------------
    # Helpers internes
    # ------------------------------------------------------------------

    def _resolve(self, path: str) -> str:
        """Résoudre un chemin potentiellement relatif en chemin absolu."""
        if os.path.isabs(path):
            return path
        # Les chemins dans le log sont relatifs à la racine du repo (cwd quand
        # room_scan_manual.py a été lancé, donc self._base_dir).
        candidate = os.path.join(self._base_dir, path)
        if os.path.exists(candidate):
            return os.path.abspath(candidate)
        # Fallback : essayer depuis le cwd actuel
        if os.path.exists(path):
            return os.path.abspath(path)
        # Retourner le chemin non résolu — l'appelant gèrera FileNotFoundError
        return path
