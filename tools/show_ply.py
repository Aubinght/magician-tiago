#!/usr/bin/env python3
"""Affiche les PLY un par un. Ferme la fenêtre pour passer au suivant."""
import sys
import open3d as o3d

paths = sys.argv[1:]
if not paths:
    sys.exit("Usage: python show_ply.py file1.ply [file2.ply ...]")

for i, p in enumerate(paths):
    pcd = o3d.io.read_point_cloud(p)
    print(f"[{i+1}/{len(paths)}] {p}: {len(pcd.points):,} points  (ferme la fenêtre pour continuer)")
    o3d.visualization.draw_geometries([pcd], window_name=f"[{i+1}/{len(paths)}] {p}")

print("Terminé.")
