import cv2
import numpy as np
import torch

# created : 10/05/2026
# last updated 10/05/2026 by @aubin

DEPTH_SCALE = 1000.0      # Orbbec Astra S: uint16 PNG values in mm


def png_depth_to_pt(depth_png_path, rgb_png_path, R, T, save_path, zfar,
                    scene_scale_factor=10.0, depth_scale=DEPTH_SCALE):
    """
    Convert an Orbbec Astra S depth PNG + RGB PNG to a .pt frame dict readable by MAGICIAN.

    The output format matches camera.capture_image() in macarons_utils.py:
        rgb  : (1, H, W, 3) float32 in [0, 1]
        zbuf : (1, H, W, 1) float32 in MAGICIAN internal units (metres * scene_scale_factor)
               -1 for invalid pixels (no return or beyond zfar)
        mask : (1, H, W, 1) bool — True where zbuf > -1
        R    : (1, 3, 3) rotation matrix  (PyTorch3D format, from RtabmapPoseWrapper)
        T    : (1, 3)    translation      (PyTorch3D format, from RtabmapPoseWrapper)
        zfar : float in MAGICIAN internal units

    Args:
        depth_png_path   : path to uint16 depth PNG (Orbbec values in mm)
        rgb_png_path     : path to uint8 RGB PNG
        R                : (1, 3, 3) tensor
        T                : (1, 3) tensor
        save_path        : output .pt path
        zfar             : max valid depth in MAGICIAN internal units
        scene_scale_factor: MAGICIAN internal scale (default 10.0, from training config)
        depth_scale      : divisor to convert raw PNG values to metres (default 1000.0)
    """
    # --- Depth ---------------------------------------------------------------
    # IMREAD_UNCHANGED is mandatory: default imread truncates to 8-bit
    depth_raw = cv2.imread(depth_png_path, cv2.IMREAD_UNCHANGED)
    if depth_raw is None:
        raise FileNotFoundError(f"Cannot read depth image: {depth_png_path}")
    if depth_raw.dtype != np.uint16:
        raise ValueError(
            f"Expected uint16 depth PNG, got {depth_raw.dtype}. "
            "Check IMREAD_UNCHANGED and camera encoding."
        )

    # mm → metres → MAGICIAN internal units
    zbuf_np = depth_raw.astype(np.float32) / depth_scale * scene_scale_factor  # (H, W)

    # depth=0 in PNG means no return → MAGICIAN convention: -1
    zbuf_np[depth_raw == 0] = -1.0
    # beyond zfar → also invalid
    zbuf_np[zbuf_np > zfar] = -1.0

    zbuf = torch.from_numpy(zbuf_np).unsqueeze(0).unsqueeze(-1)  # (1, H, W, 1)
    mask = (zbuf > -1).bool()                                     # (1, H, W, 1)

    # --- RGB -----------------------------------------------------------------
    bgr = cv2.imread(rgb_png_path)
    if bgr is None:
        raise FileNotFoundError(f"Cannot read RGB image: {rgb_png_path}")
    rgb_np = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    rgb = torch.from_numpy(rgb_np).unsqueeze(0)  # (1, H, W, 3)

    # --- Save ----------------------------------------------------------------
    torch.save({
        'rgb': rgb,
        'zbuf': zbuf,
        'mask': mask,
        'R': R,
        'T': T,
        'zfar': zfar,
    }, save_path)
