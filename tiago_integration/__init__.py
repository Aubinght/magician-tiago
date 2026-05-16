"""
tiago_integration — extensions MAGICIAN pour le robot TIAGo physique.

Modules
-------
capture_provider    : CaptureResult, CaptureFn, CameraIntrinsics,
                      RobotCaptureProvider, ScanLogCaptureProvider
frame_integration   : integrate_capture()
testing             : FakeNavigationBridge
tsdf_fusion         : TSDFFusion, voxel_deduplicate
rtabmap_pose        : RtabmapPoseWrapper, pose_to_matrix, invert_transform
depth_conversion    : png_depth_to_pt
"""

from .tsdf_fusion import TSDFFusion, voxel_deduplicate
from .capture_provider import (
    CaptureResult,
    CaptureFn,
    CameraIntrinsics,
    RobotCaptureProvider,
    ScanLogCaptureProvider,
)
from .frame_integration import integrate_capture
from .testing import FakeNavigationBridge

__all__ = [
    # TSDF
    "TSDFFusion",
    "voxel_deduplicate",
    # Capture providers
    "CaptureResult",
    "CaptureFn",
    "CameraIntrinsics",
    "RobotCaptureProvider",
    "ScanLogCaptureProvider",
    # Intégration frame
    "integrate_capture",
    # Test doubles
    "FakeNavigationBridge",
    # Point d'entrée planification (lazy import)
    "compute_magician_trajectory_tiago",
]


def compute_magician_trajectory_tiago(*args, **kwargs):
    """Lazy import — évite de charger les dépendances lourdes au simple import."""
    from .magician_planning_tiago import compute_magician_trajectory_tiago as _impl
    return _impl(*args, **kwargs)
