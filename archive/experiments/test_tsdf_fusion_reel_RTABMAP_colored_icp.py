"""
Fusion TSDF avec poses RTAB-Map + raffinement Colored ICP.

Pipeline :
    1. Charge deux paires RGB-D réelles (Orbbec Astra S / TIAGo)
    2. Convertit les poses RTAB-Map (map->camera) en extrinsèques
    3. Utilise la pose relative RTAB-Map comme INIT pour un Colored ICP
       → exploite à la fois la géométrie (normals) et la couleur RGB
    4. Intègre les deux frames dans le volume TSDF avec les poses raffinées

Lancement :
    python test_tsdf_fusion_reel_RTABMAP_colored_icp.py

Résultats :
    merged_reel_cicp.ply  -> nuage fusionné après raffinement
    frame0_reel.ply       -> nuage frame 0 (repère caméra, debug)
    frame1_reel.ply       -> nuage frame 1 (repère caméra, debug)
"""

import sys, os
import numpy as np
import cv2
import open3d as o3d

_HERE  = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.abspath(os.path.join(_HERE, ".."))
_ROOT  = os.path.abspath(os.path.join(_PARENT, "..", "..", ".."))  # MAGICIAN_last
_TIAGO = os.path.join(_ROOT, "tiago_integration")
if not os.path.isdir(_TIAGO):
    _TIAGO = _PARENT    # fallback : tsdf_fusion.py copié dans le parent
sys.path.insert(0, _PARENT)
sys.path.insert(0, _TIAGO)

from rtabmap_pose import RtabmapPoseWrapper
from tsdf_fusion import TSDFFusion

# ---------------------------------------------------------------------------
# Paramètres caméra — Orbbec Astra S / TIAGo
# ---------------------------------------------------------------------------
FX, FY       = 521.82, 521.83
CX, CY       = 331.75, 236.73
IMG_H, IMG_W = 480, 640
MIN_DEPTH    = 0.1
MAX_DEPTH    = 8.0
VOXEL_SIZE   = 0.01      # 1 cm
DEPTH_SCALE  = 1000.0    # PNG uint16 mm -> m

_IMG = os.path.join(_PARENT, "images_reelles")
PAIRS = [
    (os.path.join(_IMG, "snapshot_20260506_185440_rgb.jpg"),
     os.path.join(_IMG, "snapshot_20260506_185440_depth.png")),
    (os.path.join(_IMG, "snapshot_20260506_185452_rgb.jpg"),
     os.path.join(_IMG, "snapshot_20260506_185452_depth.png")),
]

# Poses RTAB-Map (TF map->camera) — issues du log ROS (snap_rgbd_pose)
RTABMAP_POSES = [
    {
        "translation": (0.12459857585035627, 0.6924600444485856, 1.3931315523950492),
        "quaternion":  (0.625255909287286, -0.3446253862790203, 0.340339342222576, -0.6119293449156276),
    },
    {
        "translation": (0.07769862243533687, 0.7012158500071692, 1.3931315523950492),
        "quaternion":  (0.6811874836124987, -0.21376440568136365, 0.21220672547186192, -0.6672755777771839),
    },
]

# ---------------------------------------------------------------------------
# Chargement
# ---------------------------------------------------------------------------

def load_frame(rgb_path: str, depth_path: str):
    raw = cv2.imread(rgb_path)
    if raw is None:
        raise FileNotFoundError(f"RGB introuvable : {rgb_path}")
    rgb = cv2.cvtColor(raw, cv2.COLOR_BGR2RGB)

    if depth_path.endswith(".npy"):
        depth_m = np.load(depth_path).astype(np.float32)
    else:
        raw_depth = cv2.imread(depth_path, cv2.IMREAD_UNCHANGED)
        if raw_depth is None:
            raise FileNotFoundError(f"Depth introuvable : {depth_path}")
        depth_m = raw_depth.astype(np.float32) / DEPTH_SCALE

    depth_m[(depth_m < MIN_DEPTH) | (depth_m > MAX_DEPTH)] = 0.0

    if depth_m.shape != (IMG_H, IMG_W):
        depth_m = cv2.resize(depth_m, (IMG_W, IMG_H), interpolation=cv2.INTER_NEAREST)
    if rgb.shape[:2] != (IMG_H, IMG_W):
        rgb = cv2.resize(rgb, (IMG_W, IMG_H))

    return rgb, depth_m


# ---------------------------------------------------------------------------
# Reprojection depth + couleur -> nuage Open3D
# ---------------------------------------------------------------------------

def depth_to_pcd(depth_m: np.ndarray, rgb: np.ndarray) -> o3d.geometry.PointCloud:
    """Nuage 3D dans le repère caméra, avec couleur (nécessaire pour Colored ICP)."""
    H, W = depth_m.shape
    u, v = np.meshgrid(np.arange(W), np.arange(H))
    Z = depth_m
    X = (u - CX) * Z / FX
    Y = (v - CY) * Z / FY

    valid = Z > 0
    pts    = np.stack([X[valid], Y[valid], Z[valid]], axis=1).astype(np.float32)
    colors = rgb[valid].astype(np.float32) / 255.0

    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts)
    pcd.colors = o3d.utility.Vector3dVector(colors)
    return pcd


# ---------------------------------------------------------------------------
# Raffinement Colored ICP
# ---------------------------------------------------------------------------

def refine_with_colored_icp(pcd_ref: o3d.geometry.PointCloud,
                             pcd_src: o3d.geometry.PointCloud,
                             init_transform: np.ndarray):
    """
    Affine la transformation T_ref_src (pcd_src -> pcd_ref) par Colored ICP.

    Retourne (T_refined, fitness, correction_m) sans prendre de décision :
    l'appelant choisit quelle pose utiliser.
    """
    ds_ref = pcd_ref.voxel_down_sample(VOXEL_SIZE * 2)
    ds_src = pcd_src.voxel_down_sample(VOXEL_SIZE * 2)

    radius_normal = VOXEL_SIZE * 6
    ds_ref.estimate_normals(
        o3d.geometry.KDTreeSearchParamHybrid(radius=radius_normal, max_nn=30))
    ds_src.estimate_normals(
        o3d.geometry.KDTreeSearchParamHybrid(radius=radius_normal, max_nn=30))

    reg = o3d.pipelines.registration.registration_colored_icp(
        source=ds_src,
        target=ds_ref,
        max_correspondence_distance=VOXEL_SIZE * 10,
        init=init_transform,
        estimation_method=(
            o3d.pipelines.registration.TransformationEstimationForColoredICP()
        ),
        criteria=o3d.pipelines.registration.ICPConvergenceCriteria(
            max_iteration=100, relative_fitness=1e-6, relative_rmse=1e-6,
        ),
    )

    delta      = np.linalg.inv(init_transform) @ reg.transformation
    correction = np.linalg.norm(delta[:3, 3])
    rtab_disp  = np.linalg.norm(init_transform[:3, 3])

    print(f"  Colored ICP : fitness={reg.fitness:.3f}  rmse={reg.inlier_rmse*100:.2f} cm")
    print(f"  Correction vs RTAB-Map : {correction*100:.2f} cm  "
          f"(déplacement RTAB-Map : {rtab_disp*100:.2f} cm)")

    return reg.transformation, reg.fitness, correction


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    intrinsic_o3d = o3d.camera.PinholeCameraIntrinsic(
        IMG_W, IMG_H, FX, FY, CX, CY)

    # 1. Chargement
    print("=== Chargement ===")
    frames = []
    for i, (rgb_p, dep_p) in enumerate(PAIRS):
        rgb, depth = load_frame(rgb_p, dep_p)
        d_valid = depth[depth > 0]
        print(f"  Frame {i}: {len(d_valid):,} pixels valides | "
              f"depth [{d_valid.min():.2f}, {d_valid.max():.2f}] m")
        frames.append((rgb, depth))

    # 2. Nuages colorés (repère caméra)
    print("\n=== Nuages caméra ===")
    pcd0 = depth_to_pcd(frames[0][1], frames[0][0])
    pcd1 = depth_to_pcd(frames[1][1], frames[1][0])
    print(f"  pcd0 : {len(pcd0.points):,} pts  |  pcd1 : {len(pcd1.points):,} pts")
    o3d.io.write_point_cloud(os.path.join(_HERE, "frame0_reel.ply"), pcd0)
    o3d.io.write_point_cloud(os.path.join(_HERE, "frame1_reel.ply"), pcd1)

    # 3. Poses RTAB-Map -> extrinsèques world->camera
    print("\n=== RTAB-Map poses ===")
    pose_wrapper = RtabmapPoseWrapper()

    pose_wrapper.update_from_tf(**RTABMAP_POSES[0])
    extrinsic_0 = pose_wrapper.get_extrinsic()

    pose_wrapper.update_from_tf(**RTABMAP_POSES[1])
    extrinsic_1 = pose_wrapper.get_extrinsic()

    for i, ext in enumerate([extrinsic_0, extrinsic_1]):
        t = -ext[:3, :3].T @ ext[:3, 3]
        print(f"  cam{i} in world : ({t[0]:.3f}, {t[1]:.3f}, {t[2]:.3f}) m")

    # 4. Raffinement Colored ICP
    print("\n=== Colored ICP raffinement ===")
    T_01_init = extrinsic_0 @ np.linalg.inv(extrinsic_1)
    T_01_refined, fitness, correction = refine_with_colored_icp(pcd0, pcd1, T_01_init)
    extrinsic_1_icp = np.linalg.inv(T_01_refined) @ extrinsic_0

    # 5. Fusion TSDF × 2 variantes : RTAB-Map seul  et  ICP raffiné
    def fuse_and_save(extr1: np.ndarray, out_name: str, label: str):
        tsdf = TSDFFusion(
            x_min=np.array([-10.0, -1.5,  0.0]),
            x_max=np.array([ 10.0,  3.0, 10.0]),
            voxel_size=VOXEL_SIZE,
            depth_max=MAX_DEPTH,
        )
        tsdf.integrate(frames[0][1], frames[0][0], intrinsic_o3d, extrinsic_0)
        tsdf.integrate(frames[1][1], frames[1][0], intrinsic_o3d, extr1)
        merged_pts = tsdf.extract_point_cloud()
        print(f"  {label} : {len(merged_pts):,} pts")

        pts   = merged_pts.numpy()
        pts_h = np.hstack([pts, np.ones((len(pts), 1), dtype=np.float32)])
        colors   = np.zeros((len(pts), 3), dtype=np.float32)
        colored  = np.zeros(len(pts), dtype=bool)

        # Projeter sur chaque frame dans l'ordre ; frame i colore les points
        # pas encore couverts — stratégie "premier vu = couleur conservée"
        per_frame = []
        for extr, rgb_img in zip([extrinsic_0, extr1], frames):
            pts_cam = (extr @ pts_h.T).T[:, :3]
            Xc, Yc, Zc = pts_cam[:, 0], pts_cam[:, 1], pts_cam[:, 2]
            u = FX * Xc / Zc + CX
            v = FY * Yc / Zc + CY
            valid = (~colored) & (Zc > 0) & (u >= 0) & (u < IMG_W) & (v >= 0) & (v < IMG_H)
            if np.any(valid):
                u_int = np.clip(np.floor(u[valid]).astype(np.int32), 0, IMG_W - 1)
                v_int = np.clip(np.floor(v[valid]).astype(np.int32), 0, IMG_H - 1)
                colors[valid] = rgb_img[0].astype(np.float32)[v_int, u_int] / 255.0
                colored |= valid
            per_frame.append(np.sum(valid))

        n_total = np.sum(colored)
        breakdown = "  ".join(f"f{i}={n}" for i, n in enumerate(per_frame))
        print(f"    couleurs : {n_total}/{len(pts)} pts "
              f"({100*n_total/len(pts):.1f}%)  [{breakdown}]")

        out = o3d.geometry.PointCloud()
        out.points = o3d.utility.Vector3dVector(pts)
        out.colors = o3d.utility.Vector3dVector(colors)
        path = os.path.join(_HERE, out_name)
        o3d.io.write_point_cloud(path, out)
        print(f"    -> {path}")

    print("\n=== TSDF Fusion (deux variantes) ===")
    fuse_and_save(extrinsic_1,     "merged_rtabmap.ply",  "RTAB-Map seul")
    fuse_and_save(extrinsic_1_icp, "merged_cicp.ply",     "RTAB-Map + ICP")

    print("\nComparez merged_rtabmap.ply et merged_cicp.ply dans MeshLab/CloudCompare.")


if __name__ == "__main__":
    main()
