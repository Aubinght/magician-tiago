#!/usr/bin/env python3
"""
generate_video.py — Génère une vidéo 360° orbite à partir du scan PLY.

Usage:
    python3 tools/generate_video.py output_scan/13_05_20h40/

Modes :
    --mode pointcloud  (défaut) rend le nuage hires_v01cm — couleurs exactes, très net
    --mode mesh        rend le mesh Poisson — surfaces lisses

Produit : output_scan/13_05_20h40/orbit_video.mp4

Dépendances : open3d (miniforge3), ffmpeg (brew)
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import open3d as o3d
from PIL import Image


# ──────────────────────────────────────────────
# Paramètres vidéo (modifiables en CLI)
# ──────────────────────────────────────────────
DEFAULT_FPS = 30
DEFAULT_FRAMES = 900          # 30 s à 30 fps — 1 tour complet
DEFAULT_W = 1920
DEFAULT_H = 1080
ELEVATION_DEG = 10.0          # degrés au-dessus de l'horizontale
POINT_SIZE = 2.0              # taille des points (mode pointcloud)
BACKGROUND = np.array([1.0, 1.0, 1.0])


# ──────────────────────────────────────────────
# Chargement
# ──────────────────────────────────────────────

def load_pointcloud(scan_dir: Path, input_file: Path = None) -> o3d.geometry.PointCloud:
    """Charge le meilleur nuage disponible (hires_v01cm > corrected_v02cm)."""
    if input_file is not None:
        if not input_file.exists():
            sys.exit(f"Fichier introuvable : {input_file}")
        print(f"  Point cloud : {input_file.name}")
        pcd = o3d.io.read_point_cloud(str(input_file))
        print(f"  {len(pcd.points):,} points · couleurs: {pcd.has_colors()}")
        return pcd
    candidates = [
        scan_dir / "scan_final_hires_v01cm.ply",
        scan_dir / "scan_final_corrected_v02cm.ply",
    ]
    for p in candidates:
        if p.exists():
            print(f"  Point cloud : {p.name}")
            pcd = o3d.io.read_point_cloud(str(p))
            print(f"  {len(pcd.points):,} points · couleurs: {pcd.has_colors()}")
            return pcd
    sys.exit(f"Aucun nuage de points trouvé dans {scan_dir}")


def load_mesh(scan_dir: Path) -> o3d.geometry.TriangleMesh:
    mesh_path = scan_dir / "scan_final_mesh.ply"
    if not mesh_path.exists():
        sys.exit(f"Mesh introuvable : {mesh_path}\nLance d'abord make_mesh_from_scan.py")
    print(f"  Mesh : {mesh_path.name}")
    mesh = o3d.io.read_triangle_mesh(str(mesh_path))
    if not mesh.has_vertex_normals():
        mesh.compute_vertex_normals()
    print(f"  {len(mesh.vertices):,} sommets · {len(mesh.triangles):,} triangles")
    return mesh


# ──────────────────────────────────────────────
# Orbite caméra
# ──────────────────────────────────────────────

def _camera_orbit(n_frames: int, elevation_deg: float) -> list[dict]:
    poses = []
    elev = np.radians(elevation_deg)
    for i in range(n_frames):
        theta = 2 * np.pi * i / n_frames
        front = np.array([
            np.cos(theta) * np.cos(elev),
            np.sin(theta) * np.cos(elev),
            np.sin(elev),
        ])
        poses.append({"front": front, "up": np.array([0.0, 0.0, 1.0])})
    return poses


# ──────────────────────────────────────────────
# Rendu
# ──────────────────────────────────────────────

def render_video(
    geometry,
    output_path: Path,
    mode: str = "pointcloud",
    n_frames: int = DEFAULT_FRAMES,
    fps: int = DEFAULT_FPS,
    width: int = DEFAULT_W,
    height: int = DEFAULT_H,
    elevation_deg: float = ELEVATION_DEG,
    point_size: float = POINT_SIZE,
) -> None:
    bb = geometry.get_axis_aligned_bounding_box()
    center = bb.get_center()
    extents = np.asarray(bb.max_bound) - np.asarray(bb.min_bound)
    diagonal = float(np.linalg.norm(extents))
    print(f"  Centre : {np.round(center, 2)}  diagonale : {diagonal:.2f} m")
    print(f"  {n_frames} frames @ {fps} fps → {n_frames / fps:.0f} s")

    poses = _camera_orbit(n_frames, elevation_deg)
    tmp_dir = Path(tempfile.mkdtemp(prefix="magician_video_"))
    print(f"  Frames → {tmp_dir}")

    try:
        vis = o3d.visualization.Visualizer()
        vis.create_window(width=width, height=height, visible=False)
        vis.add_geometry(geometry)

        opt = vis.get_render_option()
        opt.background_color = BACKGROUND
        opt.light_on = False
        if mode == "pointcloud":
            opt.point_size = point_size
        else:
            opt.mesh_show_back_face = True
            opt.mesh_show_wireframe = False

        ctr = vis.get_view_control()
        ctr.set_lookat(center.tolist())
        ctr.set_zoom(0.45)

        for i, pose in enumerate(poses):
            ctr.set_front(pose["front"].tolist())
            ctr.set_up(pose["up"].tolist())
            vis.poll_events()
            vis.update_renderer()
            img = vis.capture_screen_float_buffer(do_render=True)
            arr = (np.asarray(img) * 255).astype(np.uint8)
            Image.fromarray(arr).save(str(tmp_dir / f"frame_{i:04d}.png"))
            if i % 60 == 0:
                print(f"  [{100 * i // n_frames:3d}%] frame {i}/{n_frames}")

        vis.destroy_window()

        print(f"  Assemblage → {output_path.name}")
        subprocess.run([
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", str(tmp_dir / "frame_%04d.png"),
            "-c:v", "libx264", "-preset", "slow", "-crf", "17",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(output_path),
        ], check=True, capture_output=True)

        print(f"\n  Vidéo : {output_path}  ({output_path.stat().st_size / 1e6:.1f} MB)")

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scan_dir", nargs="?", default=None, help="Dossier du scan (ex: output_scan/13_05_20h40/)")
    parser.add_argument("--input", type=str, default=None, help="Fichier PLY direct (remplace la détection automatique dans scan_dir)")
    parser.add_argument("--mode", choices=["pointcloud", "mesh"], default="pointcloud",
                        help="pointcloud (défaut, net) ou mesh (Poisson, lisse)")
    parser.add_argument("--frames", type=int, default=DEFAULT_FRAMES)
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS)
    parser.add_argument("--width", type=int, default=DEFAULT_W)
    parser.add_argument("--height", type=int, default=DEFAULT_H)
    parser.add_argument("--elevation", type=float, default=ELEVATION_DEG,
                        help="Élévation caméra en degrés (défaut 10)")
    parser.add_argument("--point-size", type=float, default=POINT_SIZE,
                        help="Taille des points en mode pointcloud (défaut 2.0)")
    parser.add_argument("--output", type=str, default=None)
    args = parser.parse_args()

    input_file = Path(args.input).resolve() if args.input else None

    if input_file is None and args.scan_dir is None:
        sys.exit("Fournir scan_dir ou --input")

    scan_dir = Path(args.scan_dir).resolve() if args.scan_dir else input_file.parent
    if args.scan_dir and not scan_dir.is_dir():
        sys.exit(f"Dossier introuvable : {scan_dir}")

    if args.output:
        output_path = Path(args.output).resolve()
    elif input_file:
        output_path = input_file.with_suffix(".mp4")
    else:
        output_path = scan_dir / "orbit_video.mp4"

    print(f"\n=== generate_video.py  [{args.mode}] ===")
    print(f"  Scan dir : {scan_dir}")
    print(f"  Sortie   : {output_path}")

    if args.mode == "pointcloud":
        geom = load_pointcloud(scan_dir, input_file)
    else:
        geom = load_mesh(scan_dir)

    render_video(
        geom, output_path,
        mode=args.mode,
        n_frames=args.frames,
        fps=args.fps,
        width=args.width,
        height=args.height,
        elevation_deg=args.elevation,
        point_size=args.point_size,
    )


if __name__ == "__main__":
    main()
