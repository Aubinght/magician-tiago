"""
Lightweight RTAB-Map pose wrapper for TSDF fusion.

This module does NOT run RTAB-Map. It just converts a camera pose
(from TF, e.g. map -> camera_optical_frame) into the world->camera
extrinsic needed by TSDFFusion.integrate().

Typical use:

    from rtabmap_pose import RtabmapPoseWrapper

    pose = RtabmapPoseWrapper()
    pose.update_from_tf(
        translation=(tx, ty, tz),
        quaternion=(qx, qy, qz, qw),
    )
    extrinsic = pose.get_extrinsic()  # 4x4 world->camera

Pass extrinsic into tsdf.integrate(..., extrinsic).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Tuple, Union

import numpy as np
import torch


def _normalize_quat(q: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(q)
    if norm == 0.0:
        raise ValueError("Quaternion norm is zero")
    return q / norm


def quat_to_rot(q_xyzw: Iterable[float]) -> np.ndarray:
    """
    Convert a quaternion (x, y, z, w) into a 3x3 rotation matrix.
    Uses ROS quaternion convention.
    """
    q = np.array(q_xyzw, dtype=np.float64).reshape(4)
    q = _normalize_quat(q)
    x, y, z, w = q

    xx = x * x
    yy = y * y
    zz = z * z
    xy = x * y
    xz = x * z
    yz = y * z
    wx = w * x
    wy = w * y
    wz = w * z

    return np.array(
        [
            [1.0 - 2.0 * (yy + zz), 2.0 * (xy - wz), 2.0 * (xz + wy)],
            [2.0 * (xy + wz), 1.0 - 2.0 * (xx + zz), 2.0 * (yz - wx)],
            [2.0 * (xz - wy), 2.0 * (yz + wx), 1.0 - 2.0 * (xx + yy)],
        ],
        dtype=np.float64,
    )


def pose_to_matrix(translation_xyz: Iterable[float],
                   quaternion_xyzw: Iterable[float]) -> np.ndarray:
    """Build a 4x4 homogeneous transform from translation + quaternion."""
    t = np.array(translation_xyz, dtype=np.float64).reshape(3)
    r = quat_to_rot(quaternion_xyzw)
    T = np.eye(4, dtype=np.float64)
    T[:3, :3] = r
    T[:3, 3] = t
    return T


def invert_transform(T: np.ndarray) -> np.ndarray:
    """Invert a 4x4 rigid transform."""
    if T.shape != (4, 4):
        raise ValueError("Expected a 4x4 matrix")
    R = T[:3, :3]
    t = T[:3, 3]
    T_inv = np.eye(4, dtype=np.float64)
    T_inv[:3, :3] = R.T
    T_inv[:3, 3] = -R.T @ t
    return T_inv


@dataclass
class RtabmapPoseWrapper:
    """
    Store the latest RTAB-Map camera pose and expose TSDF extrinsics.

    The pose is expected as camera-in-world (map -> camera). The TSDF
    integration needs world->camera extrinsic, so we invert it.
    """

    _cam_in_world: np.ndarray | None = None

    def update_from_tf(self,
                       translation: Tuple[float, float, float],
                       quaternion: Tuple[float, float, float, float]) -> None:
        """Update the internal pose from TF (map -> camera)."""
        self._cam_in_world = pose_to_matrix(translation, quaternion)

    def get_extrinsic(self) -> np.ndarray:
        """
        Return world->camera extrinsic (4x4 float64). Raises if not set.
        """
        if self._cam_in_world is None:
            raise RuntimeError("Pose not set. Call update_from_tf() first.")
        return invert_transform(self._cam_in_world)

    def get_cam_in_world(self) -> np.ndarray:
        """Return the last camera-in-world transform (4x4 float64)."""
        if self._cam_in_world is None:
            raise RuntimeError("Pose not set. Call update_from_tf() first.")
        return self._cam_in_world.copy()

    def get_pytorch3d_RT(
        self,
        device: Union[str, "torch.device"] = "cpu",
    ) -> Tuple["torch.Tensor", "torch.Tensor"]:
        """
        Return the camera pose in PyTorch3D convention.

        PyTorch3D uses row-vector convention:
            X_view = X_world @ R + T
        which means R.T is the world-to-camera rotation matrix.

        Derivation
        ----------
        Let cam_in_world = [[R_wc, t_w], [0,0,0,1]]  (camera-to-world).
        PyTorch3D requires R_pytorch3d = R_wc and T_pytorch3d = -R_wc.T @ t_w,
        which is exactly extrinsic[:3, 3] from invert_transform(cam_in_world).

        Returns
        -------
        R : (1, 3, 3) float32 tensor  — R_wc, satisfies PyTorch3D convention.
        T : (1, 3)    float32 tensor  — translation in camera frame.

        Raises
        ------
        RuntimeError if update_from_tf() has not been called yet.
        """
        cam_in_world = self.get_cam_in_world()          # (4, 4) float64
        extrinsic    = self.get_extrinsic()              # (4, 4) float64

        R_np = cam_in_world[:3, :3].astype(np.float32)  # R_wc  (3, 3)
        T_np = extrinsic[:3, 3].astype(np.float32)      # –R_cw @ t_w  (3,)

        R = torch.from_numpy(R_np).unsqueeze(0).to(device)  # (1, 3, 3)
        T = torch.from_numpy(T_np).unsqueeze(0).to(device)  # (1, 3)
        return R, T
