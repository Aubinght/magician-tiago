#!/usr/bin/env python3
"""
p01_extract_frames.py — Étape 1 du pipeline P01.

Lit un scan_log.json, copie les images RGB dans un dossier plat avec nommage
systématique (frame_0000.jpg, frame_0001.jpg, …) et sauvegarde frame_mapping.json.

frame_mapping.json est utilisé par p01_align_poses.py pour faire la
correspondance MASt3R image → pose RTAB-Map.

Usage:
    python tools/p01_extract_frames.py Results_frames_magician/20/05_18h33/
    python tools/p01_extract_frames.py Results_frames_magician/20/05_18h33/ --output_dir /tmp/mast3r_frames/
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent


def extract_frames(scan_dir: Path, output_dir: Path) -> None:
    log_path = scan_dir / "scan_log.json"
    if not log_path.exists():
        sys.exit(f"scan_log.json introuvable : {log_path}")

    with open(log_path) as f:
        log = json.load(f)

    output_dir.mkdir(parents=True, exist_ok=True)

    mapping = []
    for i, entry in enumerate(log):
        rgb_rel = entry.get("rgb_path")
        if rgb_rel is None:
            print(f"  [!] frame {i} sans rgb_path, ignorée")
            continue

        src = _PROJECT_ROOT / rgb_rel
        if not src.exists():
            print(f"  [!] frame {i} RGB introuvable : {src}")
            continue

        suffix = src.suffix  # .jpg ou .png
        dst_name = f"frame_{i:04d}{suffix}"
        dst = output_dir / dst_name
        shutil.copy2(src, dst)

        mapping.append({
            "frame_idx": i,
            "extracted_name": dst_name,
            "rgb_path": rgb_rel,
            "depth_path": entry.get("depth_path"),
            "translation": entry["translation"],
            "quaternion": entry["quaternion"],
            "commanded_tilt_rad": entry.get("commanded_tilt_rad"),
        })

    mapping_path = output_dir / "frame_mapping.json"
    with open(mapping_path, "w") as f:
        json.dump(mapping, f, indent=2)

    print(f"  {len(mapping)} frames extraites → {output_dir}")
    print(f"  Mapping sauvegardé  → {mapping_path.name}")
    print(f"\n  Prochaine étape :")
    print(f"    python tools/p01_run_mast3r.py {output_dir}/")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scan_dir", help="Dossier contenant scan_log.json")
    parser.add_argument("--output_dir", default=None,
                        help="Dossier de sortie pour les frames extraites (défaut: scan_dir/mast3r_frames/)")
    args = parser.parse_args()

    scan_dir = Path(args.scan_dir).resolve()
    output_dir = Path(args.output_dir).resolve() if args.output_dir else scan_dir / "mast3r_frames"

    print(f"\n=== P01 — Extraction frames RGB ===")
    print(f"  Source : {scan_dir}")
    print(f"  Sortie : {output_dir}")
    extract_frames(scan_dir, output_dir)


if __name__ == "__main__":
    main()
