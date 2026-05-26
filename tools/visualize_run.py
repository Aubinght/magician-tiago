#!/usr/bin/env python3
"""
Visualisation du run MAGICIAN (frames 0–90, repère ROS map, mètres).

Affiche dans Open3D :
  - Nuage de points reconstruit (PLY)
  - Trajectoire caméra  (ligne bleu→rouge : début→fin)
  - Sphères aux positions caméra (même colormap)
  - Flèches de direction optique tous les --frustum-step frames
  - Repère de l'origine ROS map

Source des positions :
  scan_log.json → champ 'translation' = T_map_cam (FK), repère ROS map, mètres.

Mapping scan_log → frame (path_analysis.md) :
  scan_log[0–84] = frames 0–90  (85 captures valides)
  scan_log[85]   = frame 91 (manuel, exclu ici)

Usage :
    python3 tools/visualize_run.py \\
        Results_frames_magician/20/05_18h33/
"""

import argparse
import json
import os
import sys

import numpy as np
import open3d as o3d


PLY_FILENAME = "s_BEST_scan_final_hires_v01cm_dmax30dm_norows50-128_norows0-15.ply"
N_ENTRIES_0_90 = 85   # scan_log[0:85] = frames 0–90


# ── Helpers ────────────────────────────────────────────────────────────────────

def quat_xyzw_to_rot(q):
    """Quaternion (x,y,z,w) → matrice de rotation R_wc (3×3), convention ROS."""
    x, y, z, w = q
    return np.array([
        [1 - 2*(y*y + z*z),     2*(x*y - w*z),     2*(x*z + w*y)],
        [    2*(x*y + w*z), 1 - 2*(x*x + z*z),     2*(y*z - w*x)],
        [    2*(x*z - w*y),     2*(y*z + w*x), 1 - 2*(x*x + y*y)],
    ], dtype=np.float64)


def parse_scan_log(path, n_entries):
    """
    Charge n_entries entrées du scan_log.json.

    Retourne :
        positions  (N, 3) float64  centres caméra en repère ROS map (mètres)
        rotations  list[ndarray]   R_wc (3×3) caméra-vers-monde pour chaque frame
    """
    with open(path) as f:
        log = json.load(f)

    positions, rotations = [], []
    for entry in log[:n_entries]:
        t = entry['translation']   # déjà une liste Python (json.load)
        q = entry['quaternion']    # idem
        positions.append(np.array(t[:3], dtype=np.float64))
        rotations.append(quat_xyzw_to_rot(q))

    return np.array(positions), rotations


def lerp_color(t):
    """t ∈ [0,1] → bleu (début) → rouge (fin)."""
    return [float(t), 0.15, float(1.0 - t)]


# ── Géométries Open3D ──────────────────────────────────────────────────────────

def make_trajectory(positions):
    n = len(positions)
    ls = o3d.geometry.LineSet()
    ls.points = o3d.utility.Vector3dVector(positions)
    ls.lines  = o3d.utility.Vector2iVector([[i, i + 1] for i in range(n - 1)])
    ls.colors = o3d.utility.Vector3dVector(
        [lerp_color(i / max(n - 2, 1)) for i in range(n - 1)]
    )
    return ls


def make_spheres(positions, radius=0.04):
    n = len(positions)
    meshes = []
    for i, pos in enumerate(positions):
        s = o3d.geometry.TriangleMesh.create_sphere(radius=radius)
        s.translate(pos)
        s.paint_uniform_color(lerp_color(i / max(n - 1, 1)))
        meshes.append(s)
    return meshes


def make_optical_arrows(positions, rotations, step=5,
                        arrow_len=0.20, arrow_radius=0.012):
    """
    Flèche dans la direction optique (Z caméra dans le monde).

    La caméra xtion a son axe Z pointant dans la direction de visée.
    En repère ROS map : direction = R_wc @ [0,0,1] = 3ème colonne de R_wc.
    """
    n = len(positions)
    geoms = []
    z_default = np.array([0.0, 0.0, 1.0])

    for i in range(0, n, step):
        z_world = rotations[i][:, 2]          # axe optique dans le monde

        arrow = o3d.geometry.TriangleMesh.create_arrow(
            cylinder_radius=arrow_radius,
            cone_radius=arrow_radius * 2.2,
            cylinder_height=arrow_len * 0.72,
            cone_height=arrow_len * 0.28,
        )

        axis  = np.cross(z_default, z_world)
        a_norm = np.linalg.norm(axis)
        if a_norm > 1e-6:
            angle = np.arccos(np.clip(np.dot(z_default, z_world), -1.0, 1.0))
            R_align = o3d.geometry.get_rotation_matrix_from_axis_angle(
                axis / a_norm * angle
            )
            arrow.rotate(R_align, center=[0, 0, 0])
        elif np.dot(z_default, z_world) < 0:
            # anti-parallèle : rotation 180° autour de X
            arrow.rotate(
                o3d.geometry.get_rotation_matrix_from_axis_angle([np.pi, 0, 0]),
                center=[0, 0, 0],
            )

        arrow.translate(positions[i])
        arrow.paint_uniform_color(lerp_color(i / max(n - 1, 1)))
        geoms.append(arrow)

    return geoms


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Visualise la trajectoire MAGICIAN + nuage de points dans Open3D."
    )
    parser.add_argument('run_dir',
                        help='Dossier du run (ex. Results_frames_magician/20/05_18h33/)')
    parser.add_argument('--frustum-step', type=int, default=5,
                        help='Affiche une flèche de direction tous les N frames (défaut: 5)')
    parser.add_argument('--ply', default=None, metavar='PATH',
                        help='PLY à charger à la place du fichier par défaut')
    parser.add_argument('--no-pointcloud', action='store_true',
                        help='Désactive le chargement du PLY')
    parser.add_argument('--no-path', action='store_true',
                        help='Désactive la trajectoire, les sphères et les flèches (nuage seul)')
    parser.add_argument('--no-arrows', action='store_true',
                        help='Désactive les flèches de direction optique')
    parser.add_argument('--no-origin', action='store_true',
                        help='Désactive le repère de l\'origine ROS (axes X/Y/Z)')
    parser.add_argument('--white-bg', action='store_true',
                        help='Fond blanc (défaut: noir)')
    parser.add_argument('--point-size', type=float, default=1.5,
                        help='Taille des points du nuage (défaut: 1.5)')
    parser.add_argument('--save', default=None, metavar='PATH',
                        help='Enregistre un screenshot PNG avant d\'ouvrir la fenêtre interactive')
    args = parser.parse_args()

    scan_log_path = os.path.join(args.run_dir, 'scan_log.json')
    ply_path      = args.ply if args.ply else os.path.join(args.run_dir, PLY_FILENAME)

    if not os.path.exists(scan_log_path):
        sys.exit(f"[ERREUR] scan_log.json introuvable : {scan_log_path}")

    print(f"Lecture scan_log.json — {N_ENTRIES_0_90} entrées (frames 0–90)…")
    positions, rotations = parse_scan_log(scan_log_path, N_ENTRIES_0_90)
    print(f"  {len(positions)} positions chargées")

    geoms = []

    # Nuage de points
    if not args.no_pointcloud:
        if os.path.exists(ply_path):
            print(f"Chargement PLY : {os.path.basename(ply_path)}")
            pcd = o3d.io.read_point_cloud(ply_path)
            print(f"  {len(pcd.points):,} points")
            geoms.append(pcd)
        else:
            print(f"[WARN] PLY non trouvé, visualisation sans nuage : {ply_path}")

    # Trajectoire et positions
    if not args.no_path:
        geoms.append(make_trajectory(positions))
        geoms += make_spheres(positions)

    # Flèches de direction optique
    if not args.no_path and not args.no_arrows:
        geoms += make_optical_arrows(positions, rotations, step=args.frustum_step)

    # Repère de l'origine ROS map
    if not args.no_origin:
        geoms.append(o3d.geometry.TriangleMesh.create_coordinate_frame(size=0.4))

    center = positions.mean(axis=0)
    print(f"Centre de la scène : x={center[0]:.2f}  y={center[1]:.2f}  z={center[2]:.2f}")

    vis = o3d.visualization.Visualizer()
    vis.create_window(
        window_name="MAGICIAN — Trajectoire frames 0–90  |  repère ROS map (mètres)",
        width=1600, height=1000,
    )
    for g in geoms:
        vis.add_geometry(g)

    opt = vis.get_render_option()
    opt.point_size       = args.point_size
    opt.background_color = np.array([1.0, 1.0, 1.0]) if args.white_bg else np.array([0.1, 0.1, 0.1])
    opt.light_on         = False   # point cloud : couleurs directes, pas de shading

    ctrl = vis.get_view_control()
    ctrl.set_zoom(0.40)
    ctrl.set_front([0.0, 0.0, -1.0])
    ctrl.set_lookat(center.tolist())
    ctrl.set_up([0.0, -1.0, 0.0])

    if args.save:
        vis.poll_events()
        vis.update_renderer()
        vis.capture_screen_image(args.save, do_render=True)
        print(f"Screenshot enregistré : {args.save}")

    print("Fenêtre ouverte — fermer pour quitter.")
    vis.run()
    vis.destroy_window()


if __name__ == '__main__':
    main()
