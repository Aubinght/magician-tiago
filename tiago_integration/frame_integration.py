"""
Intégration d'une frame capturée dans le pipeline MAGICIAN-TIAGo.

Ce module implémente la séquence centrale de Maillon 4 :

    CaptureResult
        → pose (translation + quaternion)
            → extrinsique world→camera (4×4) pour TSDFFusion
            → R, T PyTorch3D pour le fichier .pt MAGICIAN
        → depth PNG uint16 (mm) + image RGB uint8
            → TSDFFusion.integrate()   [si tsdf fourni]
            → png_depth_to_pt()        → fichier .pt
    Retour : chemin absolu du fichier .pt

Dépendances
-----------
- tiago_integration.capture_provider  : CaptureResult, CameraIntrinsics
- tiago_integration.depth_conversion  : png_depth_to_pt, DEPTH_SCALE
- tiago_integration.rtabmap_pose      : RtabmapPoseWrapper
- open3d                              : lecture depth / TSDF (GPU ou CPU)
- cv2                                 : lecture PNG / JPG

Performances
------------
La depth PNG est lue deux fois : une fois pour le TSDF (en float32 mètres),
une fois via png_depth_to_pt() (directement depuis le fichier).  C'est délibéré
pour garder png_depth_to_pt() autonome et réutilisable.  Sur GPU, le TSDF étant
en CUDA, le surcoût de lecture est négligeable par rapport à l'intégration.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Optional

import cv2
import numpy as np
import torch

from tiago_integration.capture_provider import CaptureResult, CameraIntrinsics
from tiago_integration.depth_conversion import png_depth_to_pt, DEPTH_SCALE
from tiago_integration.rtabmap_pose import RtabmapPoseWrapper

if TYPE_CHECKING:
    from tiago_integration.tsdf_fusion import TSDFFusion


def integrate_capture(
    result: CaptureResult,
    intrinsics: CameraIntrinsics,
    tsdf: Optional["TSDFFusion"],
    zfar: float,
    output_dir: str,
    frame_idx: int,
    device: torch.device,
    scene_scale_factor: float = 10.0,
    depth_scale: float = DEPTH_SCALE,
) -> str:
    """
    Convertit un CaptureResult en fichier .pt MAGICIAN et intègre dans le TSDF.

    Séquence
    --------
    1. Construire la pose caméra-dans-monde depuis translation + quaternion.
    2. En extraire R, T PyTorch3D (pour le .pt) et l'extrinsique world→camera
       (pour le TSDF).
    3. Si tsdf n'est pas None : charger la depth PNG en float32 mètres, charger
       l'image RGB uint8, appeler tsdf.integrate().
    4. Appeler png_depth_to_pt() pour écrire le fichier .pt dans output_dir.

    Args
    ----
    result            : CaptureResult retourné par un capture provider.
    intrinsics        : Intrinsèques caméra (fx, fy, cx, cy, width, height).
    tsdf              : Instance TSDFFusion, ou None pour sauter l'intégration.
    zfar              : Profondeur maximale valide en unités internes MAGICIAN
                        (= metres × scene_scale_factor).  Correspond à camera.zfar.
    output_dir        : Répertoire où le fichier .pt est écrit.
    frame_idx         : Index de la frame, utilisé pour nommer le fichier
                        (frame_0000.pt, frame_0001.pt, …).
    device            : Torch device pour les tenseurs R, T.
    scene_scale_factor: Facteur d'échelle mètres → unités MAGICIAN (défaut 10.0).
    depth_scale       : Diviseur pour convertir les valeurs PNG brutes en mètres
                        (défaut 1000.0 pour des valeurs en mm).

    Returns
    -------
    Chemin absolu du fichier .pt écrit.

    Raises
    ------
    FileNotFoundError  si rgb_path ou depth_path est inaccessible.
    RuntimeError       si la pose est invalide (quaternion nul, etc.).
    """
    os.makedirs(output_dir, exist_ok=True)
    pt_path = os.path.join(output_dir, f"frame_{frame_idx:04d}.pt")

    # ── 1. Pose ───────────────────────────────────────────────────────────────
    pose_wrapper = RtabmapPoseWrapper()
    pose_wrapper.update_from_tf(result['translation'], result['quaternion'])

    R, T          = pose_wrapper.get_pytorch3d_RT(device=device)   # (1,3,3), (1,3)
    extrinsic_4x4 = pose_wrapper.get_extrinsic()                   # (4,4) float64

    # ── 2. TSDF integration ───────────────────────────────────────────────────
    if tsdf is not None:
        depth_raw = cv2.imread(result['depth_path'], cv2.IMREAD_UNCHANGED)
        if depth_raw is None:
            raise FileNotFoundError(
                f"[integrate_capture] Impossible de lire la depth : "
                f"{result['depth_path']}"
            )
        # uint16 mm → float32 mètres ; 0 = no-return, laisser à 0 (TSDF l'ignore)
        depth_m = depth_raw.astype(np.float32) / depth_scale
        # Artefact barre IR Orbbec Astra S — même masque que _load_real_frame()
        depth_m[0:128, :] = 0.0

        bgr = cv2.imread(result['rgb_path'])
        if bgr is None:
            raise FileNotFoundError(
                f"[integrate_capture] Impossible de lire le RGB : "
                f"{result['rgb_path']}"
            )
        color_np = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)  # (H, W, 3) uint8

        tsdf.integrate(depth_m, color_np, intrinsics.to_open3d(), extrinsic_4x4)

    # ── 3. Sauvegarde .pt (format MAGICIAN) ───────────────────────────────────
    png_depth_to_pt(
        depth_png_path    = result['depth_path'],
        rgb_png_path      = result['rgb_path'],
        R                 = R,
        T                 = T,
        save_path         = pt_path,
        zfar              = zfar,
        scene_scale_factor= scene_scale_factor,
        depth_scale       = depth_scale,
    )

    return os.path.abspath(pt_path)
