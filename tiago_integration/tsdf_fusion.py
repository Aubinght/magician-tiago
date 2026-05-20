"""
Point cloud fusion utilities for MAGICIAN-TIAGo integration.

Two tools are provided:

- voxel_deduplicate: lightweight utility for simulation runs
  (takes world-frame torch points already produced by MAGICIAN's
  compute_partial_point_cloud; no camera intrinsics needed).

- TSDFFusion: full TSDF pipeline for the real TIAGo robot.
  Consumes metric RGB-D frames (depth in metres, standard pinhole
  intrinsics, world-to-camera extrinsics from the TF tree).
  GPU path: open3d.t.geometry.VoxelBlockGrid with CUDA (~5-10 ms/frame).
  CPU fallback: open3d.pipelines.integration.ScalableTSDFVolume
  (correct, speed not guaranteed).

Both tools return a (N, 3) float32 torch tensor in world coordinates,
ready to feed directly into MAGICIAN's fill_surface_scene / fill_cells.
"""

import numpy as np
import torch
import open3d as o3d


# ---------------------------------------------------------------------------
# Simulation helper — works with MAGICIAN's existing world-frame points
# ---------------------------------------------------------------------------

def voxel_deduplicate(pts: torch.Tensor, voxel_size: float) -> torch.Tensor:
    """
    Spatially deduplicate a world-frame point cloud via voxel downsampling.

    Replaces the random sub-sampling inside fill_surface_scene with a
    deterministic, spatially-uniform reduction.  No camera parameters needed;
    works directly with the (N, 3) tensors produced by
    Camera.compute_partial_point_cloud().

    Args:
        pts:        (N, 3) float32 torch tensor, world coordinates.
        voxel_size: voxel edge length in metres.
                    Use params.cell_resolution to match MAGICIAN's grid.

    Returns:
        (M, 3) float32 torch tensor, M <= N, same device as input.
    """
    if pts.shape[0] == 0:
        return pts

    device = pts.device
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts.detach().cpu().numpy())
    pcd_down = pcd.voxel_down_sample(voxel_size=float(voxel_size))
    pts_np = np.asarray(pcd_down.points, dtype=np.float32)
    return torch.from_numpy(pts_np).to(device)


# ---------------------------------------------------------------------------
# Real-robot TSDF fusion — for TIAGo with metric RGB-D data
# ---------------------------------------------------------------------------

class TSDFFusion:
    """
    Incremental TSDF fusion driven by TIAGo's RealSense depth frames.

    Scene bounds (x_min, x_max) must match the MAGICIAN Scene objects so
    that extracted points fall within fill_cells' bounding box check.

    Typical usage in a ROS 2 node on the external Linux PC:

        tsdf = TSDFFusion(
            x_min=settings.scene.x_min,
            x_max=settings.scene.x_max,
            voxel_size=params.cell_resolution,
        )

        # called for every subscribed depth frame:
        tsdf.integrate(depth_np, color_np, intrinsic_o3d, extrinsic_4x4)

        # called every N poses, instead of fill_surface_scene(…, full_pc):
        surface_pts = tsdf.extract_point_cloud()
        fill_surface_scene(surface_scene, surface_pts, …)
    """

    def __init__(self, x_min, x_max, voxel_size: float = 0.05,
                 depth_max: float = 6.0, use_gpu: bool = None):
        """
        Args:
            x_min:    scene lower bound, shape (3,) — same as Scene.x_min.
            x_max:    scene upper bound, shape (3,) — same as Scene.x_max.
            voxel_size: TSDF voxel size in metres.
            depth_max:  max valid depth in metres.
            use_gpu:  True/False to force; None = auto-detect (default).
                      Pass False when GPU VRAM is shared with another model.
        """
        self.voxel_size = float(voxel_size)
        self.sdf_trunc = 3.0 * self.voxel_size
        self.depth_max = float(depth_max)

        self.use_gpu = self._cuda_available() if use_gpu is None else bool(use_gpu)
        if self.use_gpu:
            self._init_gpu()
        else:
            self._init_cpu()

    # ------------------------------------------------------------------
    # Init
    # ------------------------------------------------------------------

    @staticmethod
    def _cuda_available() -> bool:
        try:
            import open3d.core as o3c
            return bool(o3c.cuda.is_available())
        except Exception:
            return False

    def _init_gpu(self):
        import open3d.core as o3c
        device = o3c.Device("CUDA:0")
        self._vbg = o3d.t.geometry.VoxelBlockGrid(
            attr_names=("tsdf", "weight", "color"),
            attr_dtypes=(o3c.float32, o3c.float32, o3c.float32),
            attr_channels=((1,), (1,), (3,)),
            voxel_size=self.voxel_size,
            block_resolution=16,
            block_count=50000,
            device=device,
        )

    def _init_cpu(self):
        self._volume = o3d.pipelines.integration.ScalableTSDFVolume(
            voxel_length=self.voxel_size,
            sdf_trunc=self.sdf_trunc,
            color_type=o3d.pipelines.integration.TSDFVolumeColorType.RGB8,
        )

    # ------------------------------------------------------------------
    # Integration
    # ------------------------------------------------------------------

    def integrate(self,
                  depth_np: np.ndarray,
                  color_np: np.ndarray,
                  intrinsic_o3d: "o3d.camera.PinholeCameraIntrinsic",
                  extrinsic_4x4: np.ndarray) -> None:
        """
        Integrate one RGB-D frame into the TSDF volume.

        Args:
            depth_np:      (H, W) float32, metric depth in metres.
                           From /torso_front_camera/depth/image_rect_raw
                           after uint16-mm → float32-m conversion.
            color_np:      (H, W, 3) uint8 RGB.
                           From /torso_front_camera/color/image_raw.
            intrinsic_o3d: PinholeCameraIntrinsic built from the camera_info
                           topic (fx, fy, cx, cy).
            extrinsic_4x4: (4, 4) float64 world-to-camera transform.
                           Obtained by inverting the camera-to-world pose
                           from the TF tree (camera_depth_optical_frame →
                           map or odom).
        """
        if self.use_gpu:
            self._integrate_gpu(depth_np, color_np, intrinsic_o3d, extrinsic_4x4)
        else:
            depth_mm = (depth_np * 1000.0).astype(np.uint16)
            depth_img = o3d.geometry.Image(depth_mm)
            color_img = o3d.geometry.Image(color_np)
            self._integrate_cpu(depth_img, color_img, intrinsic_o3d, extrinsic_4x4)

    def _integrate_gpu(self, depth_np, color_np, intrinsic_o3d, extrinsic_4x4):
        import open3d.core as o3c
        dev = o3c.Device("CUDA:0")
        # (float32, float32) path — only combination supported by this Open3D build
        # depth: (H, W, 1) float32 metres — from_legacy ensures correct 3D shape
        depth_img = o3d.geometry.Image(np.ascontiguousarray(depth_np.astype(np.float32)))
        depth_t = o3d.t.geometry.Image.from_legacy(depth_img).cuda()
        # color: (H, W, 3) float32 [0, 1]
        color_f32 = np.ascontiguousarray(color_np.astype(np.float32) / 255.0)
        color_t = o3d.t.geometry.Image(o3c.Tensor(color_f32, device=dev))
        intr = o3c.Tensor(intrinsic_o3d.intrinsic_matrix, dtype=o3c.float64)
        extr = o3c.Tensor(extrinsic_4x4, dtype=o3c.float64)
        frustum_block_coords = self._vbg.compute_unique_block_coordinates(
            depth_t, intr, extr,
            depth_scale=1.0, depth_max=self.depth_max,
        )
        self._vbg.integrate(
            frustum_block_coords, depth_t, color_t,
            intr, extr, depth_scale=1.0, depth_max=self.depth_max,
        )

    def _integrate_cpu(self, depth_img, color_img, intrinsic_o3d, extrinsic_4x4):
        rgbd = o3d.geometry.RGBDImage.create_from_color_and_depth(
            color_img, depth_img,
            depth_scale=1000.0,
            depth_trunc=self.depth_max,
            convert_rgb_to_intensity=False,
        )
        self._volume.integrate(rgbd, intrinsic_o3d, extrinsic_4x4)

    # ------------------------------------------------------------------
    # Extraction
    # ------------------------------------------------------------------

    def extract_point_cloud(self,
                            weight_threshold: float = 0.5) -> torch.Tensor:
        """
        Extract the reconstructed surface as a point cloud.

        Args:
            weight_threshold: minimum TSDF integration weight to include a
                              voxel (GPU path only). Higher = fewer, cleaner
                              points; lower = more complete but noisier.

        Returns:
            (N, 3) float32 torch tensor in world frame — same coordinate
            system as the extrinsics passed to integrate().
            Ready to pass directly to fill_surface_scene() or fill_cells().
        """
        if self.use_gpu:
            pcd = self._vbg.extract_point_cloud(
                weight_threshold=weight_threshold  # float32 path: confidence in [0,1), use 0.5
            )
            pts = pcd.point.positions.cpu().numpy()
        else:
            pcd = self._volume.extract_point_cloud()
            pts = np.asarray(pcd.points)
        return torch.from_numpy(pts.astype(np.float32))

