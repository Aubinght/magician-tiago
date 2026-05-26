#!/usr/bin/env python3
"""
generate_video_build.py — Vidéo de reconstruction progressive avec orbite caméra.

Charge scan_log.json, accumule le nuage frame par frame et dessine la trajectoire
bleu→rouge pendant que la caméra orbite.

Usage:
    python3 tools/generate_video_build.py \
        Results_frames_magician/20/05_18h33/

Options :
    --frames-per-scan N   Frames vidéo par frame de scan (défaut: 20)
    --fps N               Framerate vidéo (défaut: 30)
    --width / --height    Résolution (défaut: 1920×1080)
    --elevation DEG       Élévation caméra (défaut: 20)
    --orbit-deg DEG       Rotation totale (défaut: 360)
    --zoom FLOAT          Zoom Open3D (défaut: 0.5)
    --max-frames N        Limiter à N frames de scan
    --output PATH         Chemin de sortie (défaut: <scan_dir>/build_video.mp4)

Produit : <scan_dir>/build_video.mp4
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import open3d as o3d
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ── Intrinsèques caméra (identiques à build_viewer) ───────────────────────────
FX, FY, CX, CY = 521.82, 521.83, 331.75, 236.73
DEPTH_SCALE    = 1000.0
DEPTH_MAX      = 3.0
MASK_ROWS      = (0, 128)
MASK_ROWS_2    = None

# ── Vidéo ─────────────────────────────────────────────────────────────────────
DEFAULT_FRAMES_PER_SCAN = 20
DEFAULT_FPS             = 30
DEFAULT_W               = 1920
DEFAULT_H               = 1080
DEFAULT_ELEVATION_DEG   = 20.0
DEFAULT_ORBIT_DEG       = 360.0
DEFAULT_ZOOM            = 0.5
BACKGROUND              = np.array([1.0, 1.0, 1.0])
POINT_SIZE              = 2.0
MAX_LOG_FRAMES          = 85


def quat_to_rot(q):
    qx, qy, qz, qw = q
    return np.array([
        [1 - 2*(qy**2 + qz**2),  2*(qx*qy - qz*qw),  2*(qx*qz + qy*qw)],
        [2*(qx*qy + qz*qw),  1 - 2*(qx**2 + qz**2),  2*(qy*qz - qx*qw)],
        [2*(qx*qz - qy*qw),      2*(qy*qz + qx*qw),  1 - 2*(qx**2 + qy**2)],
    ])


def lerp_color(t):
    return [float(t), 0.15, float(1.0 - t)]


def load_frame(entry):
    depth_raw = cv2.imread(str(PROJECT_ROOT / entry["depth_path"]), cv2.IMREAD_UNCHANGED)
    if depth_raw is None:
        return np.zeros((0, 3)), np.zeros((0, 3))

    depth_m = depth_raw.astype(np.float32) / DEPTH_SCALE
    depth_m[MASK_ROWS[0]:MASK_ROWS[1], :] = 0.0
    if MASK_ROWS_2 is not None:
        depth_m[MASK_ROWS_2[0]:MASK_ROWS_2[1], :] = 0.0
    depth_m[depth_m > DEPTH_MAX] = 0.0

    bgr = cv2.imread(str(PROJECT_ROOT / entry["rgb_path"]))

    h, w = depth_m.shape
    u, v = np.meshgrid(np.arange(w), np.arange(h))
    mask = depth_m > 0
    z = depth_m[mask]
    pts_cam = np.stack([(u[mask] - CX) * z / FX,
                        (v[mask] - CY) * z / FY, z], axis=1)

    R = quat_to_rot(entry["quaternion"])
    t = np.array(entry["translation"])
    pts_world = (R @ pts_cam.T).T + t

    if bgr is not None:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        colors = rgb[mask] / 255.0
    else:
        colors = np.full((len(pts_world), 3), 0.6)

    return pts_world, colors


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scan_dir", help="Dossier contenant scan_log.json")
    parser.add_argument("--frames-per-scan", type=int, default=DEFAULT_FRAMES_PER_SCAN)
    parser.add_argument("--fps",             type=int,   default=DEFAULT_FPS)
    parser.add_argument("--width",           type=int,   default=DEFAULT_W)
    parser.add_argument("--height",          type=int,   default=DEFAULT_H)
    parser.add_argument("--elevation",       type=float, default=DEFAULT_ELEVATION_DEG)
    parser.add_argument("--orbit-deg",       type=float, default=DEFAULT_ORBIT_DEG)
    parser.add_argument("--orbit-start-deg", type=float, default=0.0,
                        help="Angle de départ de l'orbite en degrés (défaut: 0)")
    parser.add_argument("--zoom",            type=float, default=DEFAULT_ZOOM)
    parser.add_argument("--lookat-offset",   type=float, nargs=3, default=[0.0, 0.0, 0.0],
                        metavar=("DX", "DY", "DZ"),
                        help="Décalage du point de visée par rapport au centre (mètres, repère ROS map)")
    parser.add_argument("--no-marker",        action="store_true",
                        help="Désactiver le marqueur de position courante (sphère + flèche)")
    parser.add_argument("--max-frames",      type=int,   default=MAX_LOG_FRAMES)
    parser.add_argument("--output",          type=str,   default=None)
    args = parser.parse_args()

    scan_dir = Path(args.scan_dir).resolve()
    if not scan_dir.is_dir():
        sys.exit(f"Dossier introuvable : {scan_dir}")
    log_path = scan_dir / "scan_log.json"
    if not log_path.exists():
        sys.exit(f"scan_log.json introuvable dans {scan_dir}")

    output_path = Path(args.output).resolve() if args.output else scan_dir / "build_video.mp4"

    print(f"\n=== generate_video_build.py ===")
    print(f"  Scan dir : {scan_dir}")
    print(f"  Sortie   : {output_path}")

    with open(log_path) as f:
        log = json.load(f)
    log = log[:args.max_frames]
    N = len(log)

    # ── Chargement ────────────────────────────────────────────────────────────
    print(f"Chargement de {N} frames...")
    frame_pts  = []
    frame_cols = []
    for i, entry in enumerate(log):
        pts, cols = load_frame(entry)
        frame_pts.append(pts)
        frame_cols.append(cols)
        print(f"  {i+1:02d}/{N}  ({len(pts):,} pts)", end="\r", flush=True)
    print(f"\nTotal : {sum(len(p) for p in frame_pts):,} points")

    positions      = np.array([np.array(e["translation"][:3]) for e in log])
    rotations_list = [quat_to_rot(e["quaternion"]) for e in log]

    # Centre de la scène calculé sur toutes les positions robot
    center = (positions.min(axis=0) + positions.max(axis=0)) / 2.0 + np.array(args.lookat_offset)

    total_video_frames = N * args.frames_per_scan
    orbit_rad       = np.radians(args.orbit_deg)
    orbit_start_rad = np.radians(args.orbit_start_deg)
    elev            = np.radians(args.elevation)
    print(f"  {total_video_frames} frames vidéo @ {args.fps} fps → {total_video_frames / args.fps:.0f} s")

    # ── Rendu ─────────────────────────────────────────────────────────────────
    tmp_dir = Path(tempfile.mkdtemp(prefix="magician_build_video_"))
    print(f"  Frames → {tmp_dir}")

    try:
        vis = o3d.visualization.Visualizer()
        vis.create_window(width=args.width, height=args.height, visible=False)

        opt = vis.get_render_option()
        opt.background_color = BACKGROUND
        opt.light_on = False
        opt.point_size = POINT_SIZE
        opt.line_width = 3.0

        # Géométries mises à jour in-place
        pcd  = o3d.geometry.PointCloud()
        traj = o3d.geometry.LineSet()
        pcd.points = o3d.utility.Vector3dVector(frame_pts[0])
        pcd.colors = o3d.utility.Vector3dVector(frame_cols[0])
        vis.add_geometry(pcd)
        vis.add_geometry(traj)

        # Marqueur position courante (sphère + flèche direction optique)
        if not args.no_marker:
            dir0 = rotations_list[0] @ np.array([0.0, 0.0, 1.0])
            current_sphere = o3d.geometry.TriangleMesh.create_sphere(radius=0.04)
            current_sphere.translate(positions[0])
            current_sphere.paint_uniform_color([0.05, 0.1, 0.5])
            vis.add_geometry(current_sphere)
            current_arrow = o3d.geometry.LineSet(
                points=o3d.utility.Vector3dVector([positions[0], positions[0] + dir0 * 0.3]),
                lines=o3d.utility.Vector2iVector([[0, 1]]),
            )
            current_arrow.paint_uniform_color([0.05, 0.1, 0.5])
            vis.add_geometry(current_arrow)
        prev_marker_pos = positions[0].copy()

        ctr = vis.get_view_control()
        ctr.set_lookat(center.tolist())
        ctr.set_zoom(args.zoom)

        video_frame_idx = 0
        for scan_i in range(N):

            # Nuage accumulé
            all_pts  = np.vstack(frame_pts[:scan_i + 1])
            all_cols = np.vstack(frame_cols[:scan_i + 1])
            pcd.points = o3d.utility.Vector3dVector(all_pts)
            pcd.colors = o3d.utility.Vector3dVector(all_cols)
            vis.update_geometry(pcd)

            # Marqueur position courante
            if not args.no_marker:
                delta = positions[scan_i] - prev_marker_pos
                current_sphere.translate(delta)
                vis.update_geometry(current_sphere)
                direction = rotations_list[scan_i] @ np.array([0.0, 0.0, 1.0])
                current_arrow.points = o3d.utility.Vector3dVector(
                    [positions[scan_i], positions[scan_i] + direction * 0.3]
                )
                vis.update_geometry(current_arrow)
            prev_marker_pos = positions[scan_i].copy()

            # Trajectoire bleu→rouge
            if scan_i >= 1:
                n = scan_i + 1
                traj.points = o3d.utility.Vector3dVector(positions[:n])
                traj.lines  = o3d.utility.Vector2iVector([[k, k + 1] for k in range(n - 1)])
                traj.colors = o3d.utility.Vector3dVector(
                    [lerp_color(k / max(N - 2, 1)) for k in range(n - 1)]
                )
                vis.update_geometry(traj)

            # Sous-frames orbite pour cette frame de scan
            for sub_j in range(args.frames_per_scan):
                t_global = (scan_i * args.frames_per_scan + sub_j) / total_video_frames
                theta = orbit_start_rad + orbit_rad * t_global
                front = np.array([
                    np.cos(theta) * np.cos(elev),
                    np.sin(theta) * np.cos(elev),
                    np.sin(elev),
                ])
                ctr.set_front(front.tolist())
                ctr.set_up([0.0, 0.0, 1.0])
                ctr.set_zoom(args.zoom)
                vis.poll_events()
                vis.update_renderer()
                img = vis.capture_screen_float_buffer(do_render=True)
                arr = (np.asarray(img) * 255).astype(np.uint8)
                Image.fromarray(arr).save(str(tmp_dir / f"frame_{video_frame_idx:05d}.png"))
                video_frame_idx += 1

            if scan_i % 5 == 0 or scan_i == N - 1:
                pct = 100 * (scan_i + 1) // N
                print(f"  [{pct:3d}%] scan {scan_i+1}/{N}  →  {len(all_pts):,} pts")

        vis.destroy_window()

        print(f"  Assemblage → {output_path.name}")
        subprocess.run([
            "ffmpeg", "-y",
            "-framerate", str(args.fps),
            "-i", str(tmp_dir / "frame_%05d.png"),
            "-c:v", "libx264", "-preset", "slow", "-crf", "17",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(output_path),
        ], check=True, capture_output=True)

        print(f"\n  Vidéo : {output_path}  ({output_path.stat().st_size / 1e6:.1f} MB)")

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
