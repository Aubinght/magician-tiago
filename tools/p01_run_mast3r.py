#!/usr/bin/env python3
"""
p01_run_mast3r.py — Étape 2 du pipeline P01.  NÉCESSITE GPU.

Lance MASt3R SfM sur les frames extraites par p01_extract_frames.py et sauvegarde
les poses caméra raffinées dans mast3r_poses.json.

Prérequis (machine Linux GPU) :
    pip install mast3r
    # ou : git clone https://github.com/naver/mast3r && pip install -e mast3r/

    # Télécharger les poids :
    mkdir -p checkpoints/
    wget https://download.europe.naverlabs.com/ComputerVision/MASt3R/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
         -O checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth

Usage:
    python tools/p01_run_mast3r.py Results_frames_magician/20/05_18h33/mast3r_frames/
    python tools/p01_run_mast3r.py mast3r_frames/ --checkpoint checkpoints/MASt3R_ViT...pth
    python tools/p01_run_mast3r.py mast3r_frames/ --max_pairs 50   # limiter les paires si OOM
    python tools/p01_run_mast3r.py mast3r_frames/ --chunk_size 20  # chunker l'inférence pour économiser la VRAM

Sortie :
    mast3r_poses.json dans le même dossier que les frames.
    Format : {"images": [...], "poses_c2w": [[16 floats], ...], "n_frames": N}
    poses_c2w[i] = matrice 4x4 caméra-vers-monde (row-major) pour images[i].
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Optional


DEFAULT_CHECKPOINT = "checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth"
IMAGE_SIZE = 512


def _to_device(x, device):
    if isinstance(x, dict):
        return {k: _to_device(v, device) for k, v in x.items()}
    if isinstance(x, list):
        return [_to_device(v, device) for v in x]
    if hasattr(x, "to"):
        return x.to(device)
    return x


def _strip_descriptors(x):
    """Supprime desc et desc_conf des prédictions — non nécessaires pour PointCloudOptimizer."""
    if not isinstance(x, dict):
        return x
    out = {}
    for k, v in x.items():
        if k in ("desc", "desc_conf"):
            continue
        out[k] = _strip_descriptors(v) if isinstance(v, dict) else v
    return out


def _to_cpu(x):
    if isinstance(x, dict):
        return {k: _to_cpu(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_to_cpu(v) for v in x]
    if hasattr(x, "cpu"):
        return x.cpu()
    return x


def _cat_outputs(outputs):
    """Concatène une liste de sorties inference() le long de la dimension paires."""
    if not outputs:
        return {}
    import torch
    keys = outputs[0].keys()
    result = {}
    for k in keys:
        vals = [o[k] for o in outputs]
        if isinstance(vals[0], dict):
            result[k] = _cat_outputs(vals)
        elif isinstance(vals[0], list):
            result[k] = [item for sub in vals for item in sub]
        elif vals[0] is None:
            result[k] = None
        else:
            try:
                result[k] = torch.cat(vals, dim=0)
            except Exception as e:
                raise RuntimeError(f"_cat_outputs: impossible de cat key={k!r} ({type(vals[0])}) : {e}")
    return result


def _compute_loop_closure_pairs(frames_dir: Path, n_frames: int, max_lc: int = 15):
    """
    Trouve les paires (i,j) où le robot a revisité la même position avec la même
    direction caméra : distance XY < 0.5m, angle entre axes optiques < 45°, gap > 20 frames.
    Retourne max_lc paires bien réparties sur la trajectoire.
    """
    import math
    import numpy as np

    mapping_path = frames_dir / "frame_mapping.json"
    if not mapping_path.exists():
        return []
    with open(mapping_path) as f:
        mapping = json.load(f)
    if not isinstance(mapping, list) or not mapping or 'translation' not in mapping[0]:
        return []

    positions   = [(e['translation'][0], e['translation'][1]) for e in mapping]
    quaternions = [e.get('quaternion', [0, 0, 0, 1]) for e in mapping]

    def forward(q):
        qx, qy, qz, qw = q
        return np.array([2*(qx*qz+qw*qy), 2*(qy*qz-qw*qx), 1-2*(qx*qx+qy*qy)])

    candidates = []
    for i in range(n_frames):
        for j in range(i + 20, n_frames):
            dx = positions[i][0] - positions[j][0]
            dy = positions[i][1] - positions[j][1]
            d  = math.sqrt(dx*dx + dy*dy)
            if d < 0.5:
                f1, f2 = forward(quaternions[i]), forward(quaternions[j])
                cos_a  = float(np.clip(np.dot(f1, f2) / (np.linalg.norm(f1)*np.linalg.norm(f2) + 1e-9), -1, 1))
                ang    = math.degrees(math.acos(cos_a))
                if ang < 45.0:
                    candidates.append((i, j, d, ang))

    # Trier par qualité (distance + angle faibles = meilleur overlap)
    candidates.sort(key=lambda x: x[2] + x[3] * 0.01)

    # Sélection distribuée : couvrir des régions temporelles différentes
    selected = []
    covered  = set()
    for i, j, d, ang in candidates:
        if len(selected) >= max_lc:
            break
        if i in covered and j in covered:
            continue
        selected.append((i, j))
        covered.add(i)
        covered.add(j)

    return selected


def run_mast3r(frames_dir: Path, checkpoint: Path, max_pairs: Optional[int], chunk_size: int, log_path: Path) -> None:
    try:
        import torch
        from mast3r.model import AsymmetricMASt3R
        from dust3r.inference import inference
        from dust3r.utils.image import load_images
        from dust3r.cloud_opt import global_aligner, GlobalAlignerMode
        from itertools import combinations
    except ImportError as e:
        sys.exit(
            f"Import échoué : {e}\n"
            "Installer MASt3R + DUSt3R :\n"
            "  git clone https://github.com/naver/mast3r && pip install -e mast3r/\n"
            "  pip install -e mast3r/dust3r/"
        )

    # -- Logger : stdout + fichier
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(str(log_path), mode="a"),
        ],
    )
    log = logging.getLogger("p01")
    log.info(f"=== Démarrage run_mast3r — frames_dir={frames_dir} ===")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        log.info("  [!] Aucun GPU CUDA détecté — MASt3R sera très lent sur CPU")
        print("  [!] Aucun GPU CUDA détecté — MASt3R sera très lent sur CPU")

    # -- Lister les images dans l'ordre frame_XXXX
    exts = {".jpg", ".jpeg", ".png"}
    images_paths = sorted(
        [p for p in frames_dir.iterdir() if p.suffix.lower() in exts and p.stem.startswith("frame_")],
        key=lambda p: p.stem
    )
    if not images_paths:
        sys.exit(f"Aucune image frame_XXXX trouvée dans {frames_dir}")
    print(f"  {len(images_paths)} images trouvées")

    # -- Charger le modèle
    print(f"  Chargement modèle : {checkpoint}")
    model = AsymmetricMASt3R.from_pretrained(str(checkpoint)).to(device)
    model.eval()

    # -- Construire les paires (toutes les paires ordonnées, ou limiter)
    n = len(images_paths)
    all_pairs = list(combinations(range(n), 2))
    if max_pairs is not None and len(all_pairs) > max_pairs:
        seen = set()
        ordered = []
        def add(p):
            if p not in seen:
                seen.add(p)
                ordered.append(p)

        # 1. Paires loop closure spatiales (même position + même direction caméra)
        lc_pairs = _compute_loop_closure_pairs(frames_dir, n, max_lc=15)
        for p in lc_pairs:
            add(p)
        log.info(f"  Paires loop closure spatiales : {len(lc_pairs)} — {lc_pairs[:5]}...")

        # 2. Paire endpoint explicite (première↔dernière)
        add((0, n - 1))

        # 3. Consécutives — garantit connectivité complète du graphe
        for i in range(n - 1):
            add((i, i + 1))

        # 4. Skip-2 et skip-5 pour remplir si budget restant
        for i in range(n - 2):
            add((i, i + 2))
        for i in range(n - 5):
            add((i, i + 5))

        remaining = [p for p in all_pairs if p not in seen]
        import random; random.shuffle(remaining)
        ordered.extend(remaining)
        all_pairs = ordered[:max_pairs]
        log.info(f"  Paires totales : {len(all_pairs)} (loop_closure={len(lc_pairs)}, "
                 f"consécutives={n-1}, max={max_pairs})")
    else:
        log.info(f"  {len(all_pairs)} paires générées")

    # -- Inférence MASt3R
    print(f"  Chargement images (size={IMAGE_SIZE})…")
    images = load_images([str(p) for p in images_paths], size=IMAGE_SIZE)

    pairs_input = [(images[i], images[j]) for (i, j) in all_pairs]
    n_pairs = len(pairs_input)
    cache_dir = frames_dir / "mast3r_chunk_cache"
    cache_dir.mkdir(exist_ok=True)
    log.info(f"  Cache chunks : {cache_dir}")
    log.info(f"  Inférence MASt3R… ({n_pairs} paires, chunks de {chunk_size})")

    chunk_paths = []
    for start in range(0, n_pairs, chunk_size):
        end = min(start + chunk_size, n_pairs)
        chunk_path = cache_dir / f"chunk_{start:04d}_{end:04d}.pt"
        if chunk_path.exists():
            log.info(f"    [cache] paires {start+1}–{end}/{n_pairs} — déjà sur disque")
        else:
            log.info(f"    paires {start+1}–{end}/{n_pairs}…")
            chunk = pairs_input[start:end]
            with torch.no_grad():
                out = inference(chunk, model, device, batch_size=1, verbose=False)
            out_cpu = _strip_descriptors(_to_cpu(out))
            torch.save(out_cpu, str(chunk_path))
            del out, out_cpu
            torch.cuda.empty_cache()
            log.info(f"    → sauvegardé : {chunk_path.name}")
        chunk_paths.append(chunk_path)

    # Libérer le modèle de la VRAM avant l'alignement global (2,7 Go récupérés)
    del model
    torch.cuda.empty_cache()
    log.info(f"  Modèle libéré de la VRAM.")

    # Fusion : chargement séquentiel depuis disque
    log.info(f"  Fusion de {len(chunk_paths)} chunks depuis disque…")
    chunks_out = []
    for cp in chunk_paths:
        chunks_out.append(torch.load(str(cp), map_location="cpu", weights_only=False))
    output = _cat_outputs(chunks_out)
    del chunks_out
    torch.cuda.empty_cache()

    # -- Optimisation globale (global alignment)
    log.info(f"  Alignement global (PointCloudOptimizer)…")
    scene = global_aligner(
        output,
        device=device,
        mode=GlobalAlignerMode.PointCloudOptimizer,
        verbose=True,
    )
    scene.compute_global_alignment(init="mst", niter=150, schedule="cosine", lr=0.01)

    # -- Extraire les poses
    poses_c2w = scene.get_im_poses()  # liste de tenseurs (4, 4) cam-to-world

    poses_list = []
    for T in poses_c2w:
        T_np = T.detach().cpu().numpy()
        poses_list.append(T_np.flatten().tolist())  # 16 floats, row-major

    # -- Exporter les depth maps MASt3R (RGB-only, sans artefact IR)
    import numpy as np
    import cv2

    depth_maps_dir = frames_dir / "mast3r_depths"
    depth_maps_dir.mkdir(exist_ok=True)

    depthmaps = scene.get_depthmaps()  # liste de tenseurs (H, W), unités MASt3R

    # Ancrage d'échelle : distance inter-poses MASt3R vs inter-poses RTAB-Map
    # On utilise l'échelle globale Umeyama déjà calculée dans p01_align_poses.py
    # Si pas disponible → fallback sur hauteur caméra connue (CAMERA_HEIGHT_M)
    CAMERA_HEIGHT_M = 1.1929  # hauteur caméra TIAGo (section 5 NOTES.md)
    scale_m_per_unit = None

    # Ancrage d'échelle principal : hauteur caméra physique (mesure FK, stable)
    # L'Umeyama sim3_scale est ignoré — dérivé d'un alignement avec résidu ~45 cm,
    # et la variance inter-frames (std~0.82) montre qu'un scalaire global est insuffisant.
    log.info(f"  Ancrage échelle via hauteur caméra ({CAMERA_HEIGHT_M} m) + plan sol MASt3R")
    pts3d_list = scene.get_pts3d()  # liste de tenseurs (H, W, 3) coords monde MASt3R
    heights = []
    for pts, T in zip(pts3d_list, poses_c2w):
        cam_pos = T[:3, 3].detach().cpu().numpy()
        pts_np = pts.detach().cpu().numpy().reshape(-1, 3)
        # Sol = centile 2 en Y (axe vertical MASt3R — peut être n'importe quel axe)
        # On teste les 3 axes et on prend la hauteur la plus cohérente
        for ax in range(3):
            floor_coord = np.percentile(pts_np[:, ax], 2)
            h = abs(cam_pos[ax] - floor_coord)
            if 0.1 < h < 5.0:  # hauteur plausible entre 10 cm et 5 m
                heights.append(h)
                break
    if heights:
        scale_m_per_unit = CAMERA_HEIGHT_M / np.median(heights)
        log.info(f"  Échelle via hauteur caméra : 1 unit = {scale_m_per_unit:.4f} m "
                 f"(hauteur MASt3R médiane = {np.median(heights):.4f} units)")
    else:
        scale_m_per_unit = 2.272  # fallback : valeur inter-frames run 20/05_18h33
        log.info(f"  Échelle fallback (inter-frames) : {scale_m_per_unit:.4f} m/unit")

    ASTRA_W, ASTRA_H = 640, 480  # résolution Astra S = résolution attendue par refusion_hires

    n_saved = 0
    for i, (depth_t, img_path) in enumerate(zip(depthmaps, images_paths)):
        depth_np = depth_t.detach().cpu().numpy()  # (H, W) float, unités MASt3R @ 512×384
        depth_m = depth_np * scale_m_per_unit       # mètres
        depth_mm = (depth_m * 1000).clip(0, 65535).astype(np.uint16)
        # Redimensionner à la résolution Astra (INTER_NEAREST : pas d'interpolation sur les bords)
        if depth_mm.shape != (ASTRA_H, ASTRA_W):
            depth_mm = cv2.resize(depth_mm, (ASTRA_W, ASTRA_H), interpolation=cv2.INTER_NEAREST)
        out_name = img_path.stem + "_depth.png"     # frame_0000_depth.png
        cv2.imwrite(str(depth_maps_dir / out_name), depth_mm)
        n_saved += 1

    log.info(f"  {n_saved} depth maps MASt3R sauvegardées → {depth_maps_dir}/")
    log.info(f"  Format : uint16 PNG, mm (même format Astra S)")

    # -- Sauvegarder poses + méta
    out = {
        "images": [str(p.name) for p in images_paths],
        "poses_c2w": poses_list,
        "n_frames": len(images_paths),
        "image_size": IMAGE_SIZE,
        "depth_maps_dir": str(depth_maps_dir),
        "scale_m_per_unit": scale_m_per_unit,
    }
    out_path = frames_dir / "mast3r_poses.json"
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)

    log.info(f"  Poses sauvegardées → {out_path}")
    log.info(f"  Prochaine étape : python tools/p01_align_poses.py {frames_dir}/")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames_dir", help="Dossier contenant les frame_XXXX.jpg + frame_mapping.json")
    parser.add_argument("--checkpoint", default=DEFAULT_CHECKPOINT,
                        help=f"Chemin vers les poids MASt3R (défaut: {DEFAULT_CHECKPOINT})")
    parser.add_argument("--max_pairs", type=int, default=None,
                        help="Limite le nombre de paires (utile si OOM GPU)")
    parser.add_argument("--chunk_size", type=int, default=20,
                        help="Nb de paires par chunk d'inférence (défaut 20, réduire si OOM)")
    parser.add_argument("--log", default=None,
                        help="Fichier log (défaut: frames_dir/mast3r_run.log)")
    args = parser.parse_args()

    frames_dir = Path(args.frames_dir).resolve()
    checkpoint = Path(args.checkpoint)
    if not checkpoint.exists():
        sys.exit(f"Checkpoint introuvable : {checkpoint}\n"
                 "Voir le header de ce script pour les instructions de téléchargement.")

    print(f"\n=== P01 — MASt3R SfM ===")
    print(f"  Frames : {frames_dir}")
    log_path = Path(args.log) if args.log else frames_dir / "mast3r_run.log"
    run_mast3r(frames_dir, checkpoint, args.max_pairs, args.chunk_size, log_path)


if __name__ == "__main__":
    main()
