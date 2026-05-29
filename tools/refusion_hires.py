#!/usr/bin/env python3
"""
refusion_hires.py — Re-fusion TSDF haute résolution à partir d'un scan_log.json existant.

Relit les images RGB-D brutes + poses enregistrées dans scan_log.json et relance
une intégration TSDF à voxel plus fin (défaut 2 cm au lieu de 4 cm d'origine).
Produit un nuage de points et un mesh Poisson sans toucher aux résultats existants.

Usage:
    python3 tools/refusion_hires.py \\
        output_scan/13_05_20h40/scan_log.json

Options:
    --voxel FLOAT        Taille de voxel en mètres (défaut: 0.02 = 2 cm)
    --depth INT          Profondeur Poisson pour le mesh (défaut: 10)
    --no-mesh            Ne génère pas le mesh, seulement le nuage de points
    --no-view            Ne lance pas la visualisation Open3D
    --depth-max FLOAT    Profondeur max capteur en mètres (défaut: 4.0)
    --max-tilt-deg FLOAT Exclut les frames dont |head_tilt| > seuil (défaut: pas de filtre)
"""

import sys
import json
import argparse
from pathlib import Path
from typing import Optional

import numpy as np
import cv2
import open3d as o3d

# Ajoute la racine du projet au path pour importer les modules existants
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from tiago_integration.tsdf_fusion import TSDFFusion
from tiago_integration.rtabmap_pose import RtabmapPoseWrapper

DEPTH_SCALE = 1000.0
XTION = {"width": 640, "height": 480, "fx": 521.82, "fy": 521.83, "cx": 331.75, "cy": 236.73}


def _make_intrinsic() -> o3d.camera.PinholeCameraIntrinsic:
    return o3d.camera.PinholeCameraIntrinsic(
        XTION["width"], XTION["height"],
        XTION["fx"], XTION["fy"], XTION["cx"], XTION["cy"],
    )


def _transfer_colors(pcd: o3d.geometry.PointCloud, mesh: o3d.geometry.TriangleMesh) -> None:
    tree = o3d.geometry.KDTreeFlann(pcd)
    colors = np.asarray(pcd.colors)
    vcolors = []
    for v in np.asarray(mesh.vertices):
        _, idx, _ = tree.search_knn_vector_3d(v, 1)
        vcolors.append(colors[idx[0]])
    mesh.vertex_colors = o3d.utility.Vector3dVector(np.array(vcolors))


def refusion(log_path: Path, voxel: float, depth_max: float,
             max_tilt_deg: Optional[float] = None,
             max_frames: Optional[int] = None,
             bilateral: bool = False,
             mask_rows: Optional[tuple] = None,
             mask_rows2: Optional[tuple] = None,
             border_crop: int = 0,
             override_poses: Optional[dict] = None,
             mast3r_depth_dir: Optional[Path] = None) -> o3d.geometry.PointCloud:
    with open(log_path) as f:
        log = json.load(f)

    if max_frames is not None:
        log = log[:max_frames + 1]
        print(f"  Limite entrées 0–{max_frames} : {len(log)} frames")

    if max_tilt_deg is not None:
        import math
        before = len(log)
        log = [e for e in log if abs(math.degrees(e.get("commanded_tilt_rad") or 0.0)) <= max_tilt_deg]
        print(f"  Filtre tilt ≤ {max_tilt_deg}° : {before} → {len(log)} frames conservées")

    print(f"  {len(log)} frames dans le log — voxel={voxel*100:.0f} cm")

    intrinsic = _make_intrinsic()
    # MASt3R depth : forcer CPU — le path GPU Open3D rejette les images
    # float32 sans pixels à 0 (toutes les valeurs MASt3R sont > 1.7 m).
    # Le path CPU (uint16 mm, depth_scale=1000) est plus robuste.
    force_cpu = mast3r_depth_dir is not None
    tsdf = TSDFFusion(
        x_min=[-4.0, -3.0, -2.0],
        x_max=[ 4.0,  4.0,  4.0],
        voxel_size=voxel,
        depth_max=depth_max,
        use_gpu=not force_cpu,
    )
    backend = "GPU" if tsdf.use_gpu else "CPU"
    print(f"  Backend : {backend}")

    for i, entry in enumerate(log):
        depth_path = _PROJECT_ROOT / entry["depth_path"]
        rgb_path   = _PROJECT_ROOT / entry["rgb_path"]

        # Choisir la source depth : MASt3R (RGB-only) ou Astra (par défaut)
        if mast3r_depth_dir is not None:
            mast3r_name = Path(entry["depth_path"]).stem + "_depth.png"
            mast3r_path = mast3r_depth_dir / mast3r_name
            if mast3r_path.exists():
                depth_raw = cv2.imread(str(mast3r_path), cv2.IMREAD_UNCHANGED)
            else:
                depth_raw = cv2.imread(str(depth_path), cv2.IMREAD_UNCHANGED)
        else:
            depth_raw = cv2.imread(str(depth_path), cv2.IMREAD_UNCHANGED)
        if depth_raw is None:
            print(f"  [!] frame {i+1} — depth introuvable : {depth_path.name}")
            continue
        depth_m = depth_raw.astype(np.float32) / DEPTH_SCALE
        if bilateral:
            mask_valid = depth_m > 0
            depth_filtered = cv2.bilateralFilter(depth_m, d=0, sigmaColor=0.03, sigmaSpace=5)
            depth_m = np.where(mask_valid, depth_filtered, 0.0)
        if mask_rows is not None:
            depth_m[mask_rows[0]:mask_rows[1], :] = 0.0
        if mask_rows2 is not None:
            depth_m[mask_rows2[0]:mask_rows2[1], :] = 0.0
        if border_crop > 0:
            depth_m[:border_crop, :]  = 0
            depth_m[-border_crop:, :] = 0
            depth_m[:, :border_crop]  = 0
            depth_m[:, -border_crop:] = 0

        bgr = cv2.imread(str(rgb_path))
        if bgr is None:
            print(f"  [!] frame {i+1} — RGB introuvable : {rgb_path.name}")
            continue
        color_np = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

        pose = RtabmapPoseWrapper()
        depth_key = entry.get("depth_path", "")
        if override_poses and depth_key in override_poses:
            ov = override_poses[depth_key]
            pose.update_from_tf(ov["translation"], ov["quaternion"])
        else:
            pose.update_from_tf(entry["translation"], entry["quaternion"])
        extrinsic = pose.get_extrinsic()

        tsdf.integrate(depth_m, color_np, intrinsic, extrinsic)
        print(f"  frame {i+1:02d}/{len(log)} intégrée", end="\r", flush=True)

    print()

    if tsdf.use_gpu:
        pcd = tsdf._vbg.extract_point_cloud(weight_threshold=1.0).to_legacy()
    else:
        pcd = tsdf._volume.extract_point_cloud()

    print(f"  Nuage extrait : {len(pcd.points):,} points")
    return pcd


def make_mesh(pcd: o3d.geometry.PointCloud, poisson_depth: int, density_quantile: float = 0.15) -> o3d.geometry.TriangleMesh:
    pcd_clean, _ = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
    print(f"  Après nettoyage : {len(pcd_clean.points):,} points")

    if not pcd_clean.has_normals():
        pcd_clean.estimate_normals(
            search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.05, max_nn=30)
        )
        pcd_clean.orient_normals_consistent_tangent_plane(100)

    print(f"  Reconstruction Poisson (depth={poisson_depth})...")
    mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
        pcd_clean, depth=poisson_depth, width=0, scale=1.1, linear_fit=False
    )

    density_arr = np.asarray(densities)
    mesh.remove_vertices_by_mask(density_arr < np.quantile(density_arr, density_quantile))
    print(f"  Mesh : {len(mesh.vertices):,} sommets, {len(mesh.triangles):,} triangles")

    if pcd.has_colors():
        _transfer_colors(pcd_clean, mesh)
    mesh.compute_vertex_normals()
    return mesh


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("log", help="Chemin vers scan_log.json")
    parser.add_argument("--voxel",     type=float, default=0.02, help="Taille voxel TSDF en m (défaut: 0.02)")
    parser.add_argument("--depth",     type=int,   default=10,   help="Profondeur Poisson (défaut: 10)")
    parser.add_argument("--depth-max",    type=float, default=4.0,  help="Profondeur max capteur en m (défaut: 4.0)")
    parser.add_argument("--max-tilt-deg", type=float, default=None, help="Exclut frames avec |head_tilt| > valeur (degrés)")
    parser.add_argument("--max-frames",   type=int,   default=None, help="Limite aux N premières entrées du log (0-indexé, inclus)")
    parser.add_argument("--bilateral",    action="store_true",      help="Filtre bilatéral sur depth avant TSDF (σ_color=3cm, σ_space=5px) — réduit bruit capteur")
    parser.add_argument("--mask-rows",   type=int, nargs=2, metavar=("Y_MIN", "Y_MAX"), default=None,
                        help="Masque les lignes [Y_MIN, Y_MAX) du depth (artefact barre principale)")
    parser.add_argument("--mask-rows-2", type=int, nargs=2, metavar=("Y_MIN", "Y_MAX"), default=None,
                        help="Second masque de lignes [Y_MIN, Y_MAX) du depth (ex: bande top 0 15)")
    parser.add_argument("--border-crop",   type=int,   default=0,    help="Rogne N pixels sur chaque bord de l'image depth (défaut: 0)")
    parser.add_argument("--override-poses", default=None,
                        help="JSON de poses raffinées {depth_path → {translation, quaternion}} (produit par p01_align_poses.py)")
    parser.add_argument("--mast3r-depth-dir", default=None,
                        help="Dossier contenant les depth maps MASt3R (frame_XXXX_depth.png) en remplacement des depth Astra")
    parser.add_argument("--no-mesh",      action="store_true",      help="Ne génère pas le mesh")
    parser.add_argument("--no-view",      action="store_true",      help="Pas de visu Open3D")
    args = parser.parse_args()

    log_path = Path(args.log).resolve()
    if not log_path.exists():
        sys.exit(f"Fichier introuvable : {log_path}")

    override_poses = None
    if args.override_poses:
        override_path = Path(args.override_poses).resolve()
        if not override_path.exists():
            sys.exit(f"override-poses introuvable : {override_path}")
        with open(override_path) as f:
            override_poses = json.load(f)
        print(f"  Override poses chargées : {len(override_poses)} entrées depuis {override_path.name}")

    out_dir = log_path.parent
    suffix = f"_v{int(args.voxel*100):02d}cm_dmax{int(args.depth_max*10):02d}dm"
    if args.override_poses:
        suffix += "_p01"
    if args.mast3r_depth_dir:
        suffix += "_mast3rdepth"
    if args.bilateral:
        suffix += "_bilateral"
    if args.mask_rows is not None:
        suffix += f"_norows{args.mask_rows[0]}-{args.mask_rows[1]}"
    if args.mask_rows_2 is not None:
        suffix += f"_norows{args.mask_rows_2[0]}-{args.mask_rows_2[1]}"
    if args.max_frames is not None:
        suffix += f"_f{args.max_frames:04d}"
    if args.max_tilt_deg is not None:
        suffix += f"_tilt{int(args.max_tilt_deg)}deg"
    if args.border_crop > 0:
        suffix += f"_crop{args.border_crop}px"

    print(f"\n=== Re-fusion TSDF {args.voxel*100:.0f} cm ===")
    mast3r_depth_dir = Path(args.mast3r_depth_dir).resolve() if args.mast3r_depth_dir else None
    if mast3r_depth_dir:
        print(f"  MASt3R depth maps : {mast3r_depth_dir}")

    pcd = refusion(log_path, voxel=args.voxel, depth_max=args.depth_max,
                   max_tilt_deg=args.max_tilt_deg, max_frames=args.max_frames,
                   bilateral=args.bilateral, mask_rows=args.mask_rows,
                   mask_rows2=args.mask_rows_2, border_crop=args.border_crop,
                   override_poses=override_poses,
                   mast3r_depth_dir=mast3r_depth_dir)

    pcd_out = out_dir / f"scan_final_hires{suffix}.ply"
    o3d.io.write_point_cloud(str(pcd_out), pcd)
    print(f"  Nuage sauvegardé : {pcd_out.name}")

    geom_to_show = [pcd]

    if not args.no_mesh:
        print(f"\n=== Mesh Poisson depth={args.depth} ===")
        mesh = make_mesh(pcd, poisson_depth=args.depth)
        mesh_out = out_dir / f"scan_final_hires{suffix}_mesh.ply"
        o3d.io.write_triangle_mesh(str(mesh_out), mesh)
        print(f"  Mesh sauvegardé  : {mesh_out.name}")
        geom_to_show = [mesh]

    if not args.no_view:
        label = mesh_out.name if not args.no_mesh else pcd_out.name
        print(f"\n  Ouverture visualiseur Open3D (fermer pour quitter)...")
        kwargs = {"mesh_show_back_face": True} if not args.no_mesh else {}
        o3d.visualization.draw_geometries(geom_to_show, window_name=label, **kwargs)


if __name__ == "__main__":
    main()
