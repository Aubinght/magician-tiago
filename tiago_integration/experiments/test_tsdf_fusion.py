"""
Test de la fusion TSDF sur deux paires RGB-D Orbbec Astra S.

Prérequis — placer dans le même répertoire que ce script :
    rgb_20260312_142511.png   depth_raw_20260312_142511.npy
    rgb_20260312_142521.png   depth_raw_20260312_142521.npy

Lancement :
    python test_tsdf_fusion.py

Résultats :
    merged.ply  → nuage fusionné (MeshLab / CloudCompare)
    frame0.ply  → nuage frame 0 seul
    frame1.ply  → nuage frame 1 seul
"""

import sys, os
import numpy as np
import cv2
import open3d as o3d
import torch

# ── Import TSDFFusion ─────────────────────────────────────────────────────────
_HERE  = os.path.dirname(os.path.abspath(__file__))
_ROOT  = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))   # MAGICIAN_last
_TIAGO = os.path.join(_ROOT, "tiago_integration")
if not os.path.isdir(_TIAGO):
    _TIAGO = _HERE   # fallback : tsdf_fusion.py copié à côté du script
sys.path.insert(0, _TIAGO)


from tsdf_fusion import TSDFFusion

# ─────────────────────────────────────────────────────────────────────────────
# Paramètres — identiques à ton code existant
# ─────────────────────────────────────────────────────────────────────────────
FX, FY     = 573.0, 573.0
CX, CY     = 320.0, 240.0
IMG_H, IMG_W = 480, 640
MIN_DEPTH  = 0.1      # portée min Astra S
MAX_DEPTH  = 20.0      # portée max Astra S
VOXEL_SIZE = 0.05     # 5 cm — adapté à la portée 8 m sur CPU

_IMG = os.path.join(_HERE, "images_simulations")
PAIRS = [
    (os.path.join(_IMG, "rgb_20260312_142644.png"),  os.path.join(_IMG, "depth_raw_20260312_142644.npy")),
    (os.path.join(_IMG, "rgb_20260312_142521.png"),  os.path.join(_IMG, "depth_raw_20260312_142521.npy")),
]


# ─────────────────────────────────────────────────────────────────────────────
# Chargement — reprend exactement ta logique
# ─────────────────────────────────────────────────────────────────────────────

def load_frame(rgb_path: str, depth_path: str):
    """Retourne (rgb uint8 H×W×3, depth float32 H×W en mètres, 0=invalide)."""
    rgb = cv2.cvtColor(cv2.imread(rgb_path), cv2.COLOR_BGR2RGB)  # uint8, pas /255

    depth_m = np.load(depth_path)   # déjà float32 mètres, pas de DEPTH_SCALE
    depth_m[(depth_m < MIN_DEPTH) | (depth_m > MAX_DEPTH)] = 0.0

    if depth_m.shape != (IMG_H, IMG_W):
        depth_m = cv2.resize(depth_m, (IMG_W, IMG_H), interpolation=cv2.INTER_NEAREST)
    if rgb.shape[:2] != (IMG_H, IMG_W):
        rgb = cv2.resize(rgb, (IMG_W, IMG_H))

    return rgb, depth_m.astype(np.float32)


# ─────────────────────────────────────────────────────────────────────────────
# Conversion depth → nuage Open3D (repère caméra) — même projection que ton code
# ─────────────────────────────────────────────────────────────────────────────

def depth_to_pcd(depth_m: np.ndarray) -> o3d.geometry.PointCloud:
    """Reprojecte depth (H×W float32 m) en nuage 3D, identique à ta boucle u/v."""
    H, W = depth_m.shape
    u, v = np.meshgrid(np.arange(W), np.arange(H))

    Z = depth_m
    X = (u - CX) * Z / FX
    Y = (v - CY) * Z / FY

    valid = Z > 0
    pts = np.stack([X[valid], Y[valid], Z[valid]], axis=1).astype(np.float32)

    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts)
    return pcd


# ─────────────────────────────────────────────────────────────────────────────
# ICP pour estimer la pose relative entre les deux frames
# ─────────────────────────────────────────────────────────────────────────────

def estimate_relative_pose(pcd_ref: o3d.geometry.PointCloud,
                           pcd_src: o3d.geometry.PointCloud) -> np.ndarray:
    """
    Retourne T_ref_src (4×4) tel que  p_ref ≈ T_ref_src @ p_src.
    (ICP : aligne pcd_src sur pcd_ref)
    """
    ds_ref = pcd_ref.voxel_down_sample(VOXEL_SIZE * 3)
    ds_src = pcd_src.voxel_down_sample(VOXEL_SIZE * 3)

    reg = o3d.pipelines.registration.registration_icp(
        source=ds_src,
        target=ds_ref,
        max_correspondence_distance=VOXEL_SIZE * 15,
        estimation_method=(
            o3d.pipelines.registration.TransformationEstimationPointToPoint()
        ),
        criteria=o3d.pipelines.registration.ICPConvergenceCriteria(
            max_iteration=300, relative_fitness=1e-6, relative_rmse=1e-6,
        ),
    )
    print(f"  ICP fitness={reg.fitness:.3f}  rmse={reg.inlier_rmse*100:.1f} cm")
    if reg.fitness < 0.30:
        print("  /!\\ fitness faible — chevauchement insuffisant, "
              "fusion approximative.")
    return reg.transformation   # T_ref_src


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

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

    # 2. Nuages caméra pour l'ICP (même reprojection que ton code)
    print("\n=== Nuages pour ICP ===")
    pcd0 = depth_to_pcd(frames[0][1])
    pcd1 = depth_to_pcd(frames[1][1])
    print(f"  pcd0 : {len(pcd0.points):,} pts  |  pcd1 : {len(pcd1.points):,} pts")
    o3d.io.write_point_cloud("frame0.ply", pcd0)
    o3d.io.write_point_cloud("frame1.ply", pcd1)

    # 3. Pose relative (frame 0 = origine monde)
    print("\n=== ICP ===")
    T_cam0_cam1 = estimate_relative_pose(pcd0, pcd1)

    # world→camera extrinsics :
    #   frame 0 : caméra 0 IS le monde  →  E0 = I
    #   frame 1 : E1 = inv(T_cam0_cam1)
    extrinsic_0 = np.eye(4, dtype=np.float64)
    extrinsic_1 = np.linalg.inv(T_cam0_cam1)
    t = T_cam0_cam1[:3, 3]
    print(f"  Déplacement cam0→cam1 : ({t[0]:.3f}, {t[1]:.3f}, {t[2]:.3f}) m")

    # 4. TSDF fusion
    print("\n=== TSDF Fusion ===")
    tsdf = TSDFFusion(
        x_min=np.array([-10.0, -1.5,  0.0]),
        x_max=np.array([ 10.0,  3.0, 10.0]),
        voxel_size=VOXEL_SIZE,
        depth_max=MAX_DEPTH,
    )
    print(f"  Backend : {'GPU (CUDA)' if tsdf.use_gpu else 'CPU'}")

    tsdf.integrate(frames[0][1], frames[0][0], intrinsic_o3d, extrinsic_0)
    print("  Frame 0 intégrée.")
    tsdf.integrate(frames[1][1], frames[1][0], intrinsic_o3d, extrinsic_1)
    print("  Frame 1 intégrée.")

    # 5. Extraction
    merged_pts = tsdf.extract_point_cloud()   # (N, 3) float32 torch tensor
    print(f"\n=== Résultat : {len(merged_pts):,} points fusionnés ===")
    if len(merged_pts) > 0:
        print(f"  X : [{merged_pts[:,0].min():.2f}, {merged_pts[:,0].max():.2f}] m")
        print(f"  Y : [{merged_pts[:,1].min():.2f}, {merged_pts[:,1].max():.2f}] m")
        print(f"  Z : [{merged_pts[:,2].min():.2f}, {merged_pts[:,2].max():.2f}] m")

    # 6. Sauvegarde
    out = o3d.geometry.PointCloud()
    out.points = o3d.utility.Vector3dVector(merged_pts.numpy())
    o3d.io.write_point_cloud("merged.ply", out)
    print("\nSauvegarde : merged.ply  frame0.ply  frame1.ply")
    print("-> Ouvre merged.ply dans MeshLab ou CloudCompare pour visualiser.")


if __name__ == "__main__":
    main()
