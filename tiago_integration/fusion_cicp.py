"""
Fusion TSDF multi-frame avec poses RTAB-Map + raffinement Colored ICP.

Pipeline par paire de frames consécutives :
  1. Poses RTAB-Map comme initialisation
  2. Colored ICP pour affiner la pose relative (géométrie + couleur RGB)
  3. Intégration TSDF avec la pose raffinée
  4. Colorisation 100% par reprojection multi-frame ("premier vu conservé")

Lancement :
    python fusion_cicp.py

Résultat :
    merged_cicp.ply  — nuage fusionné coloré (MeshLab / CloudCompare)
"""

import sys, os
import numpy as np
import cv2
import open3d as o3d

_HERE   = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.abspath(os.path.join(_HERE, ".."))
_ROOT   = os.path.abspath(os.path.join(_PARENT, "..", "..", ".."))
_TIAGO  = os.path.join(_ROOT, "tiago_integration")
if not os.path.isdir(_TIAGO):
    _TIAGO = _PARENT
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
VOXEL_SIZE   = 0.01
DEPTH_SCALE  = 1000.0

# ---------------------------------------------------------------------------
# Données — à mettre à jour avec les frames et poses de la session courante
# ---------------------------------------------------------------------------
_IMG = os.path.join(_PARENT, "images_reelles")

FRAMES = [
    {
        "rgb":   os.path.join(_IMG, "snapshot_20260506_185440_rgb.jpg"),
        "depth": os.path.join(_IMG, "snapshot_20260506_185440_depth.png"),
        "translation": (0.12459857585035627, 0.6924600444485856, 1.3931315523950492),
        "quaternion":  (0.625255909287286, -0.3446253862790203, 0.340339342222576, -0.6119293449156276),
    },
    {
        "rgb":   os.path.join(_IMG, "snapshot_20260506_185452_rgb.jpg"),
        "depth": os.path.join(_IMG, "snapshot_20260506_185452_depth.png"),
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
# Reprojection depth + couleur → nuage Open3D
# ---------------------------------------------------------------------------

def depth_to_pcd(depth_m: np.ndarray, rgb: np.ndarray) -> o3d.geometry.PointCloud:
    H, W = depth_m.shape
    u, v = np.meshgrid(np.arange(W), np.arange(H))
    Z = depth_m
    valid = Z > 0
    pts    = np.stack([(u - CX) * Z / FX, (v - CY) * Z / FY, Z], axis=2)[valid]
    colors = rgb[valid].astype(np.float32) / 255.0

    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts.astype(np.float32))
    pcd.colors = o3d.utility.Vector3dVector(colors)
    return pcd


# ---------------------------------------------------------------------------
# Raffinement Colored ICP
# ---------------------------------------------------------------------------

def refine_pose(pcd_ref: o3d.geometry.PointCloud,
                pcd_src: o3d.geometry.PointCloud,
                init: np.ndarray) -> tuple[np.ndarray, float]:
    """
    Affine T_ref_src par Colored ICP.
    Retourne (T_refined, fitness).
    """
    ds_ref = pcd_ref.voxel_down_sample(VOXEL_SIZE * 2)
    ds_src = pcd_src.voxel_down_sample(VOXEL_SIZE * 2)

    kd = o3d.geometry.KDTreeSearchParamHybrid(radius=VOXEL_SIZE * 6, max_nn=30)
    ds_ref.estimate_normals(kd)
    ds_src.estimate_normals(kd)

    reg = o3d.pipelines.registration.registration_colored_icp(
        source=ds_src,
        target=ds_ref,
        max_correspondence_distance=VOXEL_SIZE * 10,
        init=init,
        estimation_method=(
            o3d.pipelines.registration.TransformationEstimationForColoredICP()
        ),
        criteria=o3d.pipelines.registration.ICPConvergenceCriteria(
            max_iteration=100, relative_fitness=1e-6, relative_rmse=1e-6,
        ),
    )
    return reg.transformation, reg.fitness


# ---------------------------------------------------------------------------
# Colorisation multi-frame — "premier vu = couleur conservée"
# ---------------------------------------------------------------------------

def colorize(pts_world: np.ndarray,
             frames: list,
             extrinsics: list) -> np.ndarray:
    """
    Projette les points monde sur chaque frame dans l'ordre.
    Chaque frame colore les points pas encore couverts.
    Retourne colors (N, 3) float32 — 100% couverture si les frames couvrent la scène.
    """
    pts_h   = np.hstack([pts_world, np.ones((len(pts_world), 1), dtype=np.float32)])
    colors  = np.zeros((len(pts_world), 3), dtype=np.float32)
    covered = np.zeros(len(pts_world), dtype=bool)

    for extr, (rgb, _) in zip(extrinsics, frames):
        pts_cam = (extr @ pts_h.T).T[:, :3]
        Xc, Yc, Zc = pts_cam[:, 0], pts_cam[:, 1], pts_cam[:, 2]
        u = FX * Xc / Zc + CX
        v = FY * Yc / Zc + CY
        valid = (~covered) & (Zc > 0) & (u >= 0) & (u < IMG_W) & (v >= 0) & (v < IMG_H)
        if np.any(valid):
            u_int = np.clip(np.floor(u[valid]).astype(np.int32), 0, IMG_W - 1)
            v_int = np.clip(np.floor(v[valid]).astype(np.int32), 0, IMG_H - 1)
            colors[valid] = rgb.astype(np.float32)[v_int, u_int] / 255.0
            covered |= valid

    pct = 100 * np.sum(covered) / len(pts_world)
    print(f"  Colorisation : {np.sum(covered)}/{len(pts_world)} pts ({pct:.1f}%)")
    return colors


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    intrinsic_o3d = o3d.camera.PinholeCameraIntrinsic(IMG_W, IMG_H, FX, FY, CX, CY)
    pose_wrapper  = RtabmapPoseWrapper()

    # 1. Chargement + poses
    print("=== Chargement ===")
    frames     = []
    extrinsics = []
    pcds       = []

    for i, f in enumerate(FRAMES):
        rgb, depth = load_frame(f["rgb"], f["depth"])
        frames.append((rgb, depth))

        pose_wrapper.update_from_tf(translation=f["translation"],
                                    quaternion=f["quaternion"])
        extrinsics.append(pose_wrapper.get_extrinsic())
        pcds.append(depth_to_pcd(depth, rgb))

        d = depth[depth > 0]
        t = -extrinsics[-1][:3, :3].T @ extrinsics[-1][:3, 3]
        print(f"  Frame {i}: {len(d):,} px valides | "
              f"depth [{d.min():.2f}, {d.max():.2f}] m | "
              f"cam ({t[0]:.3f}, {t[1]:.3f}, {t[2]:.3f}) m")

    # 2. Raffinement Colored ICP sur chaque paire consécutive
    print("\n=== Colored ICP ===")
    extrinsics_refined = [extrinsics[0]]

    for i in range(len(FRAMES) - 1):
        E0, E1 = extrinsics_refined[i], extrinsics[i + 1]
        T_init = E0 @ np.linalg.inv(E1)

        T_refined, fitness = refine_pose(pcds[i], pcds[i + 1], T_init)

        delta      = np.linalg.inv(T_init) @ T_refined
        correction = np.linalg.norm(delta[:3, 3])
        rtab_disp  = np.linalg.norm(T_init[:3, 3])
        print(f"  Paire {i}→{i+1} : fitness={fitness:.3f}  "
              f"correction={correction*100:.1f} cm  "
              f"(dépl. RTAB-Map={rtab_disp*100:.1f} cm)")

        extrinsics_refined.append(np.linalg.inv(T_refined) @ E0)

    # 3. Fusion TSDF
    print("\n=== TSDF Fusion ===")
    tsdf = TSDFFusion(
        x_min=np.array([-10.0, -1.5,  0.0]),
        x_max=np.array([ 10.0,  3.0, 10.0]),
        voxel_size=VOXEL_SIZE,
        depth_max=MAX_DEPTH,
    )
    print(f"  Backend : {'GPU (CUDA)' if tsdf.use_gpu else 'CPU'}")

    for i, (extr, (rgb, depth)) in enumerate(zip(extrinsics_refined, frames)):
        tsdf.integrate(depth, rgb, intrinsic_o3d, extr)
        print(f"  Frame {i} intégrée.")

    # 4. Extraction + colorisation
    merged_pts = tsdf.extract_point_cloud()
    print(f"\n=== Résultat : {len(merged_pts):,} points ===")

    pts    = merged_pts.numpy()
    colors = colorize(pts, frames, extrinsics_refined)

    # 5. Sauvegarde
    out = o3d.geometry.PointCloud()
    out.points = o3d.utility.Vector3dVector(pts)
    out.colors = o3d.utility.Vector3dVector(colors)
    out_path = os.path.join(_HERE, "merged_cicp.ply")
    o3d.io.write_point_cloud(out_path, out)
    print(f"\nOK : {out_path}")


if __name__ == "__main__":
    main()
