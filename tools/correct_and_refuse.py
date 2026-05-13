#!/usr/bin/env python3
"""
correct_and_refuse.py — Corrige les poses par détection du plan sol, puis re-fusionne.

Pour chaque frame du scan_log.json, tente de détecter le plan du sol dans l'image
de profondeur brute. Si le sol est visible, corrige la translation Z de la pose
(et le pitch/roll si --fix-orientation est activé) pour aligner le sol détecté
sur la hauteur de référence globale. Les frames sans sol visible sont conservées
telles quelles.

Résultats sauvegardés dans le même dossier que scan_log.json, sans écraser l'existant :
  - corrected_scan_log.json          — log avec poses corrigées + rapport des corrections
  - scan_final_corrected_v02cm.ply   — nuage haute résolution (ou voxel choisi)
  - scan_final_corrected_v02cm_mesh.ply

Usage:
    python3 tools/correct_and_refuse.py \
    output_scan/13_05_20h40/scan_log.json \
    --no-view

Options:
    --voxel FLOAT          Taille de voxel TSDF (défaut: 0.02)
    --poisson-depth INT    Profondeur Poisson (défaut: 10)
    --fix-orientation      Corrige aussi le pitch/roll (expérimental)
    --no-mesh              Ne génère pas le mesh
    --no-view              Pas de visu Open3D
"""

import sys
import json
import argparse
from pathlib import Path

import numpy as np
import cv2
import open3d as o3d

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from tiago_integration.tsdf_fusion import TSDFFusion
from tiago_integration.rtabmap_pose import RtabmapPoseWrapper, quat_to_rot, invert_transform

DEPTH_SCALE = 1000.0
XTION = {"width": 640, "height": 480, "fx": 521.82, "fy": 521.83, "cx": 331.75, "cy": 236.73}
FX, FY, CX, CY = XTION["fx"], XTION["fy"], XTION["cx"], XTION["cy"]


# ---------------------------------------------------------------------------
# Détection du plan sol
# ---------------------------------------------------------------------------

def _resolve(path: str) -> str:
    """Résout un chemin relatif depuis la racine projet."""
    p = Path(path)
    return str(p if p.is_absolute() else _PROJECT_ROOT / p)


def _pts_cam_to_world(pts_cam: np.ndarray, entry: dict) -> np.ndarray:
    """Transforme (N,3) points caméra → monde via la pose de l'entry."""
    pose = RtabmapPoseWrapper()
    pose.update_from_tf(entry["translation"], entry["quaternion"])
    T = np.linalg.inv(pose.get_extrinsic())
    pts_h = np.hstack([pts_cam, np.ones((len(pts_cam), 1))])
    return (T @ pts_h.T).T[:, :3]


def reference_floor_z(ply_path: Path, tol: float = 0.30) -> float:
    """Estime la hauteur du sol depuis un nuage de points accumulé."""
    pcd = o3d.io.read_point_cloud(str(ply_path))
    pts = np.asarray(pcd.points)
    # Le sol est autour du minimum Z + tolérance
    z_min = np.percentile(pts[:, 2], 1)
    floor_candidates = pts[pts[:, 2] < z_min + tol]
    sub = o3d.geometry.PointCloud()
    sub.points = o3d.utility.Vector3dVector(floor_candidates)
    plane, _ = sub.segment_plane(0.025, 3, 1000)
    _, _, c, d = plane
    return float(-d / c) if abs(c) > 0.7 else float(z_min + tol / 2)


def detect_floor_plane(entry: dict, ref_z: float, tol: float = 0.12) -> tuple:
    """
    Détecte le plan du sol dans une frame via ROI image (tiers inférieur).

    Retourne (floor_z, plane_normal_world, n_inliers).
    floor_z = None si le sol n'est pas trouvé ou hors tolérance.
    tol : écart max accepté entre le sol détecté et ref_z.
    """
    depth_raw = cv2.imread(_resolve(entry["depth_path"]), cv2.IMREAD_UNCHANGED)
    if depth_raw is None:
        return None, None, 0
    depth_m = depth_raw.astype(np.float32) / DEPTH_SCALE

    H, W = depth_m.shape
    # ROI : tiers inférieur de l'image — contient le sol pour la plupart des orientations
    row_start = int(H * 0.55)
    roi = depth_m[row_start:, :]
    u_grid, v_grid = np.meshgrid(np.arange(W), np.arange(row_start, H))
    Z = roi
    valid = (Z > 0.3) & (Z < 4.5)
    if valid.sum() < 100:
        return None, None, int(valid.sum())

    Xc = (u_grid[valid] - CX) * Z[valid] / FX
    Yc = (v_grid[valid] - CY) * Z[valid] / FY
    pts_cam = np.stack([Xc, Yc, Z[valid]], axis=1)

    pts_world = _pts_cam_to_world(pts_cam, entry)

    # RANSAC sur tous ces points — le sol doit être le plan dominant
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts_world)
    plane, inliers = pcd.segment_plane(
        distance_threshold=0.03, ransac_n=3, num_iterations=1000
    )
    a, b, c, d = plane
    if abs(c) < 0.85:          # plan non horizontal
        return None, None, len(pts_world)

    floor_z = float(-d / c)
    if abs(floor_z - ref_z) > tol:   # sol hors tolérance → faux positif
        return None, None, len(pts_world)

    normal_world = np.array([a, b, c])
    if c < 0:
        normal_world = -normal_world
    return floor_z, normal_world, len(inliers)


# ---------------------------------------------------------------------------
# Correction de pose
# ---------------------------------------------------------------------------

def correct_pose_z(entry: dict, delta_z: float) -> dict:
    """Retourne une copie de l'entry avec la translation Z corrigée."""
    import copy
    e = copy.deepcopy(entry)
    t = list(e["translation"])
    t[2] += delta_z
    e["translation"] = tuple(t)
    return e


def correct_pose_orientation(entry: dict, floor_normal_world: np.ndarray,
                             delta_z: float) -> dict:
    """
    Corrige Z + aligne la normale du sol sur (0,0,1) en modifiant le quaternion.
    Expérimental — conserve yaw, corrige pitch/roll.
    """
    import copy
    from scipy.spatial.transform import Rotation

    e = copy.deepcopy(entry)

    # Rotation qui amène floor_normal_world vers (0,0,1)
    target = np.array([0.0, 0.0, 1.0])
    axis = np.cross(floor_normal_world, target)
    axis_norm = np.linalg.norm(axis)
    if axis_norm < 1e-6:
        return correct_pose_z(entry, delta_z)

    axis /= axis_norm
    angle = np.arccos(np.clip(np.dot(floor_normal_world, target), -1, 1))
    R_corr = Rotation.from_rotvec(axis * angle).as_matrix()

    # Applique la correction à la rotation existante
    R_orig = quat_to_rot(e["quaternion"])
    R_new = R_corr @ R_orig
    q_new = Rotation.from_matrix(R_new).as_quat()  # (x,y,z,w)
    e["quaternion"] = tuple(float(x) for x in q_new)

    # Correction Z
    t = list(e["translation"])
    t[2] += delta_z
    e["translation"] = tuple(t)
    return e


# ---------------------------------------------------------------------------
# Pipeline principal
# ---------------------------------------------------------------------------

def run(log_path: Path, voxel: float, poisson_depth: int,
        fix_orientation: bool = True, depth_max: float = 4.0, no_mesh: bool = False):

    with open(log_path) as f:
        log: list[dict] = json.load(f)

    out_dir = log_path.parent
    suffix = f"_v{int(voxel * 100):02d}cm"

    # ------------------------------------------------------------------
    # Étape 1 : détection du sol sur chaque frame
    # ------------------------------------------------------------------
    print("\n=== Étape 1/3 : Détection du plan sol ===")

    # Référence sol depuis le nuage hires déjà calculé (ou scan_final si absent)
    hires_ply = out_dir / f"scan_final_hires_v{int(voxel*100):02d}cm.ply"
    fallback_ply = out_dir / "scan_final.ply"
    ref_ply = hires_ply if hires_ply.exists() else fallback_ply
    if not ref_ply.exists():
        print(f"  [!] Nuage de référence introuvable ({ref_ply.name}). Lancez d'abord refusion_hires.py.")
        return
    ref_z = reference_floor_z(ref_ply)
    print(f"  Sol de référence (depuis {ref_ply.name}) : {ref_z:.4f} m")

    floor_results: list[tuple] = []  # (idx, floor_z, normal, n_inliers)

    for entry in log:
        fz, normal, n = detect_floor_plane(entry, ref_z=ref_z)
        floor_results.append((entry["capture_idx"], fz, normal, n))
        status = f"floor_z={fz:.4f} ({n} inliers)" if fz is not None else f"N/A ({n} pts)"
        print(f"  frame {entry['capture_idx']:02d} : {status}")

    valid = [(idx, fz, n) for idx, fz, normal, n in floor_results if fz is not None]
    if not valid:
        print("  Aucun plan sol détecté. Arrêt.")
        return

    ref_floor_z = float(np.median([fz for _, fz, _ in valid]))
    print(f"\n  Sol de référence : {ref_floor_z:.4f} m  ({len(valid)} frames valides)")

    # ------------------------------------------------------------------
    # Étape 2 : correction des poses + sauvegarde du log corrigé
    # ------------------------------------------------------------------
    print("\n=== Étape 2/3 : Correction des poses ===")
    corrected_log: list[dict] = []
    corrections_report: list[dict] = []

    floor_map = {idx: (fz, normal) for idx, fz, normal, _ in floor_results if fz is not None}

    for entry in log:
        idx = entry["capture_idx"]
        if idx not in floor_map:
            corrected_log.append(entry)
            corrections_report.append({"capture_idx": idx, "correction": "none", "delta_z": 0.0})
            continue

        fz, normal = floor_map[idx]
        delta_z = ref_floor_z - fz

        if abs(delta_z) < 0.005:
            corrected_log.append(entry)
            corrections_report.append({"capture_idx": idx, "correction": "none (delta < 5mm)", "delta_z": round(delta_z, 4)})
            print(f"  frame {idx:02d} : Δz={delta_z*100:+.1f} cm → ignoré (< 5 mm)")
            continue

        if normal is not None and fix_orientation:
            corrected = correct_pose_orientation(entry, normal, delta_z)
            mode = "z+orientation"
        else:
            corrected = correct_pose_z(entry, delta_z)
            mode = "z_only"

        corrected_log.append(corrected)
        corrections_report.append({
            "capture_idx": idx,
            "correction": mode,
            "delta_z": round(float(delta_z), 4),
            "floor_z_detected": round(float(fz), 4),
            "floor_z_reference": round(float(ref_floor_z), 4),
            "tz_before": round(float(entry["translation"][2]), 4),
            "tz_after":  round(float(corrected["translation"][2]), 4),
        })
        print(f"  frame {idx:02d} : Δz={delta_z*100:+.1f} cm  tz {entry['translation'][2]:.4f} → {corrected['translation'][2]:.4f}")

    corrected_log_path = out_dir / "corrected_scan_log.json"
    payload = {"corrections": corrections_report, "frames": corrected_log}
    corrected_log_path.write_text(json.dumps(payload, indent=2))
    print(f"\n  Log corrigé sauvegardé : {corrected_log_path.name}")

    # ------------------------------------------------------------------
    # Étape 3 : re-fusion TSDF avec poses corrigées
    # ------------------------------------------------------------------
    print(f"\n=== Étape 3/3 : Re-fusion TSDF {voxel*100:.0f} cm ===")

    intrinsic = o3d.camera.PinholeCameraIntrinsic(
        XTION["width"], XTION["height"],
        FX, FY, CX, CY,
    )
    tsdf = TSDFFusion(
        x_min=[-4.0, -3.0, -2.0],
        x_max=[4.0, 4.0, 4.0],
        voxel_size=voxel,
        depth_max=depth_max,
    )
    print(f"  Backend : {'GPU' if tsdf.use_gpu else 'CPU'}")

    for i, entry in enumerate(corrected_log):
        depth_raw = cv2.imread(_resolve(entry["depth_path"]), cv2.IMREAD_UNCHANGED)
        if depth_raw is None:
            print(f"  [!] frame {i+1} — depth introuvable")
            continue
        depth_m = depth_raw.astype(np.float32) / DEPTH_SCALE

        bgr = cv2.imread(_resolve(entry["rgb_path"]))
        if bgr is None:
            print(f"  [!] frame {i+1} — RGB introuvable")
            continue
        color_np = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

        pose = RtabmapPoseWrapper()
        pose.update_from_tf(entry["translation"], entry["quaternion"])
        extrinsic = pose.get_extrinsic()

        tsdf.integrate(depth_m, color_np, intrinsic, extrinsic)
        print(f"  frame {i+1:02d}/{len(corrected_log)} intégrée", end="\r", flush=True)

    print()

    pcd = tsdf._vbg.extract_point_cloud(weight_threshold=1.0).to_legacy() if tsdf.use_gpu \
        else tsdf._volume.extract_point_cloud()
    print(f"  Nuage extrait : {len(pcd.points):,} points")

    pcd_out = out_dir / f"scan_final_corrected{suffix}.ply"
    o3d.io.write_point_cloud(str(pcd_out), pcd)
    print(f"  Nuage sauvegardé : {pcd_out.name}")

    if no_mesh:
        return pcd_out, None

    # Mesh Poisson
    print(f"\n=== Mesh Poisson depth={poisson_depth} ===")
    pcd_clean, _ = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
    if not pcd_clean.has_normals():
        pcd_clean.estimate_normals(
            search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.05, max_nn=30)
        )
        pcd_clean.orient_normals_consistent_tangent_plane(100)

    mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
        pcd_clean, depth=poisson_depth, width=0, scale=1.1, linear_fit=False
    )
    density_arr = np.asarray(densities)
    mesh.remove_vertices_by_mask(density_arr < np.quantile(density_arr, 0.05))

    # Transfert couleurs
    tree = o3d.geometry.KDTreeFlann(pcd_clean)
    colors = np.asarray(pcd_clean.colors)
    vcolors = []
    for v in np.asarray(mesh.vertices):
        _, idx, _ = tree.search_knn_vector_3d(v, 1)
        vcolors.append(colors[idx[0]])
    mesh.vertex_colors = o3d.utility.Vector3dVector(np.array(vcolors))
    mesh.compute_vertex_normals()

    mesh_out = out_dir / f"scan_final_corrected{suffix}_mesh.ply"
    o3d.io.write_triangle_mesh(str(mesh_out), mesh)
    print(f"  Mesh : {len(mesh.vertices):,} sommets, {len(mesh.triangles):,} triangles")
    print(f"  Mesh sauvegardé : {mesh_out.name}")

    return pcd_out, mesh_out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("log",              help="Chemin vers scan_log.json")
    parser.add_argument("--voxel",          type=float, default=0.02)
    parser.add_argument("--poisson-depth",  type=int,   default=10)
    parser.add_argument("--depth-max",      type=float, default=4.0)
    parser.add_argument("--no-fix-orientation", action="store_true",
                        help="Désactive la correction pitch/roll (activée par défaut)")
    parser.add_argument("--no-mesh",        action="store_true")
    parser.add_argument("--no-view",        action="store_true")
    args = parser.parse_args()

    log_path = Path(args.log).resolve()
    if not log_path.exists():
        sys.exit(f"Fichier introuvable : {log_path}")

    result = run(log_path,
                 voxel=args.voxel,
                 poisson_depth=args.poisson_depth,
                 fix_orientation=not args.no_fix_orientation,
                 depth_max=args.depth_max,
                 no_mesh=args.no_mesh)

    if result and not args.no_view:
        _, mesh_out = result
        if mesh_out is None:
            return
        mesh = o3d.io.read_triangle_mesh(str(mesh_out))
        print("\n  Ouverture visualiseur Open3D (fermer pour quitter)...")
        o3d.visualization.draw_geometries(
            [mesh], window_name=mesh_out.name, mesh_show_back_face=True
        )


if __name__ == "__main__":
    main()
