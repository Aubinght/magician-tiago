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

Sortie :
    mast3r_poses.json dans le même dossier que les frames.
    Format : {"images": [...], "poses_c2w": [[16 floats], ...], "n_frames": N}
    poses_c2w[i] = matrice 4x4 caméra-vers-monde (row-major) pour images[i].
"""

import argparse
import json
import sys
from pathlib import Path


DEFAULT_CHECKPOINT = "checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth"
IMAGE_SIZE = 512


def run_mast3r(frames_dir: Path, checkpoint: Path, max_pairs: int | None) -> None:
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

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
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
        # Garder les paires consécutives + saut 2 + saut 5 pour la cohérence globale
        keep = set()
        for i in range(n - 1):
            keep.add((i, i + 1))
        for i in range(n - 2):
            keep.add((i, i + 2))
        for i in range(n - 5):
            keep.add((i, i + 5))
        # Compléter jusqu'à max_pairs avec les paires restantes
        remaining = [p for p in all_pairs if p not in keep]
        import random; random.shuffle(remaining)
        keep.update(remaining[: max_pairs - len(keep)])
        all_pairs = sorted(keep)
        print(f"  Paires limitées à {len(all_pairs)} (max_pairs={max_pairs})")
    else:
        print(f"  {len(all_pairs)} paires générées")

    # -- Inférence MASt3R
    print(f"  Chargement images (size={IMAGE_SIZE})…")
    images = load_images([str(p) for p in images_paths], size=IMAGE_SIZE)

    pairs_input = [(images[i], images[j]) for (i, j) in all_pairs]
    print(f"  Inférence MASt3R…")
    with torch.no_grad():
        output = inference(pairs_input, model, device, batch_size=1, verbose=False)

    # -- Optimisation globale (global alignment)
    print(f"  Alignement global (PointCloudOptimizer)…")
    scene = global_aligner(
        output,
        device=device,
        mode=GlobalAlignerMode.PointCloudOptimizer,
    )
    scene.compute_global_alignment(init="mst", niter=300, schedule="cosine", lr=0.01)

    # -- Extraire les poses
    poses_c2w = scene.get_im_poses()  # liste de tenseurs (4, 4) cam-to-world

    poses_list = []
    for T in poses_c2w:
        T_np = T.detach().cpu().numpy()
        poses_list.append(T_np.flatten().tolist())  # 16 floats, row-major

    # -- Sauvegarder
    out = {
        "images": [str(p.name) for p in images_paths],
        "poses_c2w": poses_list,
        "n_frames": len(images_paths),
        "image_size": IMAGE_SIZE,
    }
    out_path = frames_dir / "mast3r_poses.json"
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)

    print(f"  Poses sauvegardées → {out_path}")
    print(f"\n  Prochaine étape :")
    print(f"    python tools/p01_align_poses.py {frames_dir}/")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("frames_dir", help="Dossier contenant les frame_XXXX.jpg + frame_mapping.json")
    parser.add_argument("--checkpoint", default=DEFAULT_CHECKPOINT,
                        help=f"Chemin vers les poids MASt3R (défaut: {DEFAULT_CHECKPOINT})")
    parser.add_argument("--max_pairs", type=int, default=None,
                        help="Limite le nombre de paires (utile si OOM GPU)")
    args = parser.parse_args()

    frames_dir = Path(args.frames_dir).resolve()
    checkpoint = Path(args.checkpoint)
    if not checkpoint.exists():
        sys.exit(f"Checkpoint introuvable : {checkpoint}\n"
                 "Voir le header de ce script pour les instructions de téléchargement.")

    print(f"\n=== P01 — MASt3R SfM ===")
    print(f"  Frames : {frames_dir}")
    run_mast3r(frames_dir, checkpoint, args.max_pairs)


if __name__ == "__main__":
    main()
