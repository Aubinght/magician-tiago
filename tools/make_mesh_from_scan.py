#!/usr/bin/env python3
"""
make_mesh_from_scan.py — Génère un mesh surfacique à partir d'un scan PLY existant.

Script temporaire de test, ne modifie aucun résultat existant.
Lit scan_final.ply, fait une reconstruction Poisson, transfère les couleurs,
sauvegarde scan_final_mesh.ply dans le même dossier et ouvre la visu Open3D.

Usage:
    python tools/make_mesh_from_scan.py output_scan/13_05_20h40/scan_final.ply

Dépendances: open3d (env miniforge3 de base)
    python3 tools/make_mesh_from_scan.py ...
"""

import sys
import argparse
from pathlib import Path

import numpy as np
import open3d as o3d


def transfer_colors(pcd: o3d.geometry.PointCloud, mesh: o3d.geometry.TriangleMesh) -> None:
    """Copie les couleurs du nuage vers les sommets du mesh par plus proche voisin."""
    pcd_tree = o3d.geometry.KDTreeFlann(pcd)
    pcd_colors = np.asarray(pcd.colors)
    vertex_colors = []
    for v in np.asarray(mesh.vertices):
        _, idx, _ = pcd_tree.search_knn_vector_3d(v, 1)
        vertex_colors.append(pcd_colors[idx[0]])
    mesh.vertex_colors = o3d.utility.Vector3dVector(np.array(vertex_colors))


def make_mesh(input_ply: Path, poisson_depth: int = 9, density_quantile: float = 0.05,
              output_ply: Path | None = None, std_ratio: float = 2.0) -> Path:
    if output_ply is None:
        output_ply = input_ply.parent / (input_ply.stem + "_mesh.ply")
    if output_ply.exists():
        print(f"  Attention : {output_ply.name} existe déjà, il sera écrasé.")

    print(f"  Lecture : {input_ply}")
    pcd = o3d.io.read_point_cloud(str(input_ply))
    n = len(pcd.points)
    print(f"  {n:,} points — normales: {pcd.has_normals()} — couleurs: {pcd.has_colors()}")

    if not pcd.has_normals():
        print("  Calcul des normales (absentes du PLY)...")
        pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.1, max_nn=30))
        pcd.orient_normals_consistent_tangent_plane(100)

    print("  Nettoyage : suppression des outliers statistiques...")
    pcd_clean, _ = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=std_ratio)
    print(f"  {len(pcd_clean.points):,} points après nettoyage")

    # Filtre les points non finis et downsample léger pour éliminer les doublons
    pts = np.asarray(pcd_clean.points)
    mask = np.isfinite(pts).all(axis=1)
    if not mask.all():
        idx = np.where(mask)[0]
        pcd_clean = pcd_clean.select_by_index(idx)

    # Petits doublons peuvent casser Poisson — un downsample léger stabilise souvent
    pcd_clean = pcd_clean.voxel_down_sample(voxel_size=0.001)

    print(f"  Reconstruction Poisson (depth={poisson_depth})...")
    mesh = None
    try:
        mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
            pcd_clean, depth=poisson_depth, width=0, scale=1.1, linear_fit=False
        )

        # Supprime les triangles à faible densité (artefacts en bords du scan)
        density_arr = np.asarray(densities)
        threshold = np.quantile(density_arr, density_quantile)
        to_remove = density_arr < threshold
        mesh.remove_vertices_by_mask(to_remove)
        print(f"  Mesh : {len(mesh.vertices):,} sommets, {len(mesh.triangles):,} triangles")
    except Exception as e:
        print("  [WARN] Poisson reconstruction failed:", e)
        print("  Tentative de repli : Ball Pivoting (BP) reconstruction...")

        # Estime une échelle caractéristique (distance moyenne au NN)
        pcd_tree = o3d.geometry.KDTreeFlann(pcd_clean)
        pts = np.asarray(pcd_clean.points)
        sample_idx = np.linspace(0, len(pts) - 1, min(2000, len(pts))).astype(int)
        dists = []
        for i in sample_idx:
            [_, idx, dist] = pcd_tree.search_knn_vector_3d(pts[i], 2)
            if len(dist) >= 2:
                dists.append(np.sqrt(dist[1]))
        if len(dists) == 0:
            avg_dist = 0.01
        else:
            avg_dist = float(np.median(dists))

        radii = o3d.utility.DoubleVector([avg_dist * r for r in (1.5, 3.0, 6.0)])
        try:
            mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(pcd_clean, radii)
            print(f"  BP Mesh : {len(mesh.vertices):,} sommets, {len(mesh.triangles):,} triangles")
        except Exception as e2:
            sys.exit(f"Reconstruction échouée (Poisson + BP): {e2}")

    print("  Transfert des couleurs pcd → mesh...")
    if pcd.has_colors():
        transfer_colors(pcd_clean, mesh)

    mesh.compute_vertex_normals()

    print(f"  Sauvegarde : {output_ply}")
    o3d.io.write_triangle_mesh(str(output_ply), mesh)
    print("  Fait.")
    return output_ply


def visualize(mesh_path: Path) -> None:
    print("  Ouverture visualiseur Open3D (fermer la fenêtre pour quitter)...")
    mesh = o3d.io.read_triangle_mesh(str(mesh_path))
    o3d.visualization.draw_geometries(
        [mesh],
        window_name="Mesh Poisson — " + mesh_path.name,
        mesh_show_back_face=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input_ply", help="Chemin vers scan_final.ply")
    parser.add_argument("--depth", type=int, default=9, help="Profondeur Poisson (7-11, défaut 9)")
    parser.add_argument("--density-quantile", type=float, default=0.05, help="Fraction de triangles faible densité supprimés (défaut 0.05, essayer 0.10-0.40)")
    parser.add_argument("--std-ratio", type=float, default=2.0, help="Seuil outlier statistique (défaut 2.0, réduire à 1.5 pour plus de nettoyage)")
    parser.add_argument("--output", type=str, default=None, help="Chemin de sortie du mesh (défaut: <input_stem>_mesh.ply)")
    parser.add_argument("--no-view", action="store_true", help="Ne pas ouvrir la visu Open3D")
    args = parser.parse_args()

    input_path = Path(args.input_ply).resolve()
    if not input_path.exists():
        sys.exit(f"Fichier introuvable : {input_path}")

    output_path = Path(args.output).resolve() if args.output else None
    mesh_path = make_mesh(input_path, poisson_depth=args.depth, density_quantile=args.density_quantile,
                          output_ply=output_path, std_ratio=args.std_ratio)

    if not args.no_view:
        visualize(mesh_path)


if __name__ == "__main__":
    main()
