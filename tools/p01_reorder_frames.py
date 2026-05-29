#!/usr/bin/env python3
"""
p01_reorder_frames.py — Réordonne les frames MASt3R par position spatiale.

Problème : l'ordre chronologique crée une "chaîne ouverte" dans MASt3R.
Avec --max_pairs 100 (paires consécutives uniquement), les frames 0 et 85
sont spatialement proches (même zone) mais sans paire → pas de loop closure
→ pièce dupliquée dans le nuage.

Solution : trier les frames par angle depuis le centroïde de la trajectoire.
Les frames spatialement voisines deviennent consécutives → les paires
consécutives assurent le loop closure naturellement.

Usage:
    python tools/p01_reorder_frames.py \\
        Results_frames_magician/20/05_18h33/mast3r_frames/ \\
        Results_frames_magician/20/05_18h33/scan_log.json
    # → Results_frames_magician/20/05_18h33/mast3r_frames_reordered/
    # Puis :
    # python tools/p01_run_mast3r.py mast3r_frames_reordered/ \\
    #     --checkpoint checkpoints/... --max_pairs 100 --chunk_size 20
    # python tools/p01_dense_ply.py mast3r_frames_reordered/ --checkpoint ...
"""

import argparse
import json
import math
import shutil
import sys
from pathlib import Path


def nearest_neighbor_order(positions, start_idx=0):
    """Nearest-neighbor TSP — bon pour trajectoires non-convexes."""
    n = len(positions)
    unvisited = list(range(n))
    order = [start_idx]
    unvisited.remove(start_idx)
    while unvisited:
        cur = order[-1]
        cx, cy = positions[cur]
        best = min(unvisited, key=lambda j: (positions[j][0]-cx)**2 + (positions[j][1]-cy)**2)
        order.append(best)
        unvisited.remove(best)
    return order


def best_start_nn(positions):
    """Trouve le point de départ qui minimise la distance loop (dernier→premier) après NN."""
    best_start = 0
    best_loop_dist = float("inf")
    n = len(positions)
    for s in range(n):
        order = nearest_neighbor_order(positions, s)
        last, first = positions[order[-1]], positions[order[0]]
        d = math.sqrt((last[0]-first[0])**2 + (last[1]-first[1])**2)
        if d < best_loop_dist:
            best_loop_dist = d
            best_start = s
    return best_start, best_loop_dist


def angle_order(positions):
    """Tri par angle depuis le centroïde — bon pour scans en boucle circulaire."""
    cx = sum(p[0] for p in positions) / len(positions)
    cy = sum(p[1] for p in positions) / len(positions)
    angles = [math.atan2(p[1] - cy, p[0] - cx) for p in positions]
    return sorted(range(len(positions)), key=lambda i: angles[i])


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames_dir",
                        help="Dossier mast3r_frames/ (doit contenir frame_mapping.json + frame_XXXX.jpg)")
    parser.add_argument("scan_log",
                        help="Chemin vers scan_log.json (pour les positions robot)")
    parser.add_argument("--method", choices=["angle", "nn"], default="nn",
                        help="Méthode de tri : nn (défaut, nearest-neighbor) ou angle (boucles circulaires)")
    parser.add_argument("--output-dir", default=None,
                        help="Dossier de sortie (défaut : frames_dir/../mast3r_frames_reordered/)")
    parser.add_argument("--use-z", action="store_true",
                        help="Utiliser la coordonnée Z (hauteur) au lieu de Y pour le plan horizontal")
    args = parser.parse_args()

    frames_dir = Path(args.frames_dir).resolve()
    scan_log_path = Path(args.scan_log).resolve()

    mapping_path = frames_dir / "frame_mapping.json"
    if not mapping_path.exists():
        sys.exit(f"frame_mapping.json introuvable dans {frames_dir}\nLancer d'abord p01_extract_frames.py")
    if not scan_log_path.exists():
        sys.exit(f"scan_log.json introuvable : {scan_log_path}")

    with open(mapping_path) as f:
        frame_mapping = json.load(f)
        # Deux formats possibles :
        #   - liste de dicts {frame_idx, translation, ...}  (p01_extract_frames.py récent)
        #   - dict {str(frame_idx): scan_log_idx}           (ancien format)
        if isinstance(frame_mapping, list):
            # Format liste : la translation est directement dans chaque entrée
            frame_mapping_list = frame_mapping
            frame_mapping_dict = None
        else:
            frame_mapping_list = None
            frame_mapping_dict = frame_mapping

    scan_log = None
    if frame_mapping_dict is not None:
        if not scan_log_path.exists():
            sys.exit(f"scan_log.json requis pour le format dict de frame_mapping : {scan_log_path}")
        with open(scan_log_path) as f:
            scan_log = json.load(f)

    # Lister les images dans l'ordre frame_XXXX
    image_paths = sorted(
        [p for p in frames_dir.iterdir()
         if p.suffix.lower() in {".jpg", ".jpeg", ".png"} and p.stem.startswith("frame_")],
        key=lambda p: p.stem
    )
    n = len(image_paths)
    if n == 0:
        sys.exit(f"Aucune image frame_XXXX trouvée dans {frames_dir}")
    print(f"  {n} frames trouvées")

    # Extraire les positions (x, y)
    positions = []
    for i in range(n):
        if frame_mapping_list is not None:
            entry = frame_mapping_list[i]
            t = entry["translation"]
        else:
            log_idx = int(frame_mapping_dict.get(str(i), i))
            t = scan_log[log_idx]["translation"]
        positions.append((t[0], t[1]))

    # Afficher les bornes de la trajectoire
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    print(f"  Trajectoire : X=[{min(xs):.2f}, {max(xs):.2f}] Y=[{min(ys):.2f}, {max(ys):.2f}] m")
    print(f"  Centroïde   : ({sum(xs)/n:.2f}, {sum(ys)/n:.2f}) m")

    # Calculer l'ordre
    if args.method == "angle":
        order = angle_order(positions)
        print(f"  Méthode : tri par angle depuis centroïde")
    else:
        print(f"  Recherche du meilleur point de départ NN ({n} candidats)…")
        start_idx, loop_dist = best_start_nn(positions)
        order = nearest_neighbor_order(positions, start_idx=start_idx)
        print(f"  Méthode : nearest-neighbor TSP (départ frame {start_idx}, loop={loop_dist:.2f}m)")

    # Vérifier la continuité spatiale
    dists = []
    for k in range(len(order)):
        i = order[k]
        j = order[(k+1) % len(order)]  # loop back to start
        d = math.sqrt((positions[i][0]-positions[j][0])**2 + (positions[i][1]-positions[j][1])**2)
        dists.append(d)
    print(f"  Distance inter-frames consécutifs : max={max(dists):.2f}m, mean={sum(dists)/len(dists):.2f}m, "
          f"min={min(dists):.2f}m")
    print(f"  Distance frame_N → frame_0 (loop) : {dists[-1]:.2f}m")

    # Dossier de sortie
    out_dir = Path(args.output_dir).resolve() if args.output_dir else frames_dir.parent / "mast3r_frames_reordered"
    if out_dir.exists():
        print(f"  [!] Dossier existant — suppression : {out_dir}")
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    print(f"  Sortie : {out_dir}")

    # Copier les images dans le nouvel ordre (frame_0000 = premier de l'ordre spatial)
    new_mapping = []
    reorder_log = []
    for new_idx, old_idx in enumerate(order):
        src = image_paths[old_idx]
        dst = out_dir / f"frame_{new_idx:04d}{src.suffix}"
        shutil.copy2(str(src), str(dst))
        if frame_mapping_list is not None:
            orig_entry = frame_mapping_list[old_idx]
        else:
            log_idx = int(frame_mapping_dict.get(str(old_idx), old_idx))
            orig_entry = scan_log[log_idx]
            orig_entry = {"frame_idx": old_idx, "translation": orig_entry["translation"],
                          "quaternion": orig_entry.get("quaternion", [0,0,0,1])}
        new_entry = dict(orig_entry)
        new_entry["frame_idx"] = new_idx
        new_entry["original_frame_idx"] = old_idx
        new_entry["extracted_name"] = dst.name
        new_mapping.append(new_entry)
        reorder_log.append({
            "new_idx": new_idx,
            "old_idx": old_idx,
            "position_xy": list(positions[old_idx]),
        })

    # Sauvegarder le mapping mis à jour (même format liste)
    with open(out_dir / "frame_mapping.json", "w") as f:
        json.dump(new_mapping, f, indent=2)

    # Sauvegarder le log de réordonnement pour audit
    with open(out_dir / "reorder_log.json", "w") as f:
        json.dump({
            "method": args.method,
            "source_frames_dir": str(frames_dir),
            "scan_log": str(scan_log_path),
            "order": order,
            "reorder_log": reorder_log,
        }, f, indent=2)

    print(f"\n  {n} frames copiées dans {out_dir.name}/")
    print(f"  frame_mapping.json mis à jour")
    print(f"\nEtape suivante (Linux GPU) :")
    print(f"  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \\")
    print(f"  python tools/p01_run_mast3r.py {out_dir}/ \\")
    print(f"      --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \\")
    print(f"      --max_pairs 100 --chunk_size 20")
    print(f"  python tools/p01_dense_ply.py {out_dir}/ \\")
    print(f"      --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \\")
    print(f"      --conf-thr 1.5 --voxel 0.01")


if __name__ == "__main__":
    main()
