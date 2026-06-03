#!/usr/bin/env python3
"""
Map-anything inference server — lancé en sous-processus par MapAnythingClient.

Protocole stdin/stdout :
  - Attend "READY\n" → prêt à recevoir des requêtes
  - Requête  : {rgb_path}\t{astra_depth_path}\t{out_depth_path}\n
  - Réponse  : "DONE\n"  ou  "ERROR: {message}\n"
  - Les logs détaillés (scale, anchors…) vont sur stderr → terminal parent

Usage (env mapanything, Python 3.11) :
    /home/tiago/miniforge/envs/mapanything/bin/python tools/mapanything_server.py
"""

import os
import sys

import cv2
import numpy as np
import torch

# ── Constantes Astra S (depuis NOTES.md section 6) ──────────────────────────
FX, FY, CX, CY   = 521.82, 521.83, 331.75, 236.73
W_ASTRA, H_ASTRA  = 640, 480
K_ASTRA_NP        = np.array([[FX, 0., CX], [0., FY, CY], [0., 0., 1.]], dtype=np.float32)
DEPTH_SCALE       = 1000.0
IR_BAR_ROW_END    = 128   # lignes 0-127 masquées pour la barre IR


# ── Helpers ───────────────────────────────────────────────────────────────────

def _estimate_scale(pts3d_cam: np.ndarray, depth_u16: np.ndarray):
    """
    Estime le scale métrique : median(Z_astra[valid] / Z_ma_resized[valid]).

    Pixels valides : hors barre IR (rows >= 128), Astra > 0, MA > 0.
    Retourne (scale, n_anchors).  scale=None si trop peu d'ancres.
    """
    depth_m = depth_u16.astype(np.float32) / DEPTH_SCALE
    z_ma    = cv2.resize(
        pts3d_cam[:, :, 2].astype(np.float32),
        (W_ASTRA, H_ASTRA),
        interpolation=cv2.INTER_LINEAR,
    )
    valid = np.ones((H_ASTRA, W_ASTRA), dtype=bool)
    valid[:IR_BAR_ROW_END, :] = False
    valid &= (depth_u16 > 0) & (z_ma > 0)
    n = int(valid.sum())
    if n < 20:
        return None, n
    scale = float(np.median(depth_m[valid] / z_ma[valid]))
    return scale, n


def _pts3d_to_depth_png(
    pts3d_cam: np.ndarray,
    conf: np.ndarray,
    scale: float,
    out_path: str,
) -> None:
    """
    Convertit pts3d_cam scalé en depth PNG uint16 mm (640×480) et le sauvegarde.

    Pixels avec confiance < p10 → depth=0 (invalide pour le TSDF / MAGICIAN).
    Aucun masque IR appliqué (map-anything n'a pas d'artefact IR).
    """
    z_m = pts3d_cam[:, :, 2].astype(np.float32) * scale

    # Masque confiance : seuil = 10e percentile de la frame
    conf_thr = float(np.percentile(conf, 10))
    z_m[conf < conf_thr] = 0.0

    # Resize vers résolution Astra
    z_astra = cv2.resize(z_m, (W_ASTRA, H_ASTRA), interpolation=cv2.INTER_LINEAR)
    z_astra = np.clip(z_astra, 0.0, 65.535)     # max uint16 en mètres = 65.535 m
    depth_mm = (z_astra * 1000.0).astype(np.uint16)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    ok = cv2.imwrite(out_path, depth_mm)
    if not ok:
        raise IOError(f"cv2.imwrite échoué : {out_path}")


# ── Boucle principale ─────────────────────────────────────────────────────────

def main() -> None:
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

    # ── Import map-anything ───────────────────────────────────────────────────
    try:
        from mapanything.models import MapAnything
        from mapanything.utils.image import preprocess_inputs
    except ImportError as e:
        sys.stderr.write(f"[mapanything_server] Import échoué : {e}\n")
        sys.stderr.flush()
        sys.exit(1)

    cuda_available = torch.cuda.is_available()

    # Chargement sur CPU — le modèle sera déplacé sur GPU uniquement pendant
    # l'inférence (swap CPU↔GPU), ce qui libère la VRAM entre les frames pour
    # que MAGICIAN puisse utiliser le GPU (3DGS rasterizer).
    sys.stderr.write("[mapanything_server] Chargement modèle sur CPU (swap GPU à l'inférence)…\n")
    sys.stderr.flush()

    model = MapAnything.from_pretrained("facebook/map-anything")
    model.eval()

    K_tensor = torch.from_numpy(K_ASTRA_NP)   # (3,3) float32, restera sur CPU

    # ── Signal "prêt" ─────────────────────────────────────────────────────────
    sys.stdout.write("READY\n")
    sys.stdout.flush()
    sys.stderr.write("[mapanything_server] Prêt — en attente de requêtes stdin.\n")
    sys.stderr.flush()

    prev_scale: float | None = None   # fallback si trop peu d'ancres Astra

    # ── Boucle requêtes ───────────────────────────────────────────────────────
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        parts = line.split("\t")
        if len(parts) != 3:
            sys.stderr.write(f"[mapanything_server] Format invalide : {repr(line)}\n")
            sys.stderr.flush()
            sys.stdout.write("ERROR: format attendu rgb_path\\tastra_depth_path\\tout_depth_path\n")
            sys.stdout.flush()
            continue

        rgb_path, astra_depth_path, out_depth_path = parts

        try:
            # ── Lecture images ────────────────────────────────────────────────
            bgr = cv2.imread(rgb_path)
            if bgr is None:
                raise FileNotFoundError(f"Impossible de lire RGB : {rgb_path}")
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)  # (H,W,3) uint8

            depth_u16 = cv2.imread(astra_depth_path, cv2.IMREAD_UNCHANGED)
            if depth_u16 is None:
                raise FileNotFoundError(f"Impossible de lire depth : {astra_depth_path}")

            # ── Inférence map-anything (RGB-only, swap CPU↔GPU) ──────────────
            rgb_tensor = torch.from_numpy(rgb).float()   # (H,W,3) float [0,255]

            infer_device = "cuda" if cuda_available else "cpu"
            if cuda_available:
                model.to("cuda")
                torch.cuda.empty_cache()

            try:
                with torch.no_grad():
                    preds = model.infer(
                        preprocess_inputs([{
                            "img":        rgb_tensor.to(infer_device),
                            "intrinsics": K_tensor.to(infer_device),
                        }]),
                        memory_efficient_inference=True,
                        use_amp=cuda_available,
                        amp_dtype="bf16",
                        apply_mask=True,
                        mask_edges=True,
                        ignore_depth_inputs=True,   # force RGB-only
                    )

                pts3d_cam = preds[0]["pts3d_cam"].squeeze(0).detach().cpu().float().numpy()
                conf      = preds[0]["conf"].squeeze(0).detach().cpu().float().numpy()
            finally:
                # Libérer le GPU immédiatement — MAGICIAN peut l'utiliser entre deux frames
                if cuda_available:
                    model.to("cpu")
                    torch.cuda.empty_cache()

            # ── Estimation scale via pixels Astra valides ─────────────────────
            scale, n_anchor = _estimate_scale(pts3d_cam, depth_u16)

            if scale is None:
                if prev_scale is not None:
                    scale = prev_scale
                    sys.stderr.write(
                        f"[server] scale=fallback({scale:.4f})  anchors={n_anchor}\n"
                    )
                else:
                    sys.stdout.write("ERROR: scale indéterminable, pas de fallback disponible\n")
                    sys.stdout.flush()
                    sys.stderr.write("[server] Erreur : aucun scale ni fallback.\n")
                    sys.stderr.flush()
                    continue
            else:
                prev_scale = scale
                sys.stderr.write(
                    f"[server] scale={scale:.4f}  anchors={n_anchor}  "
                    f"→ {os.path.basename(out_depth_path)}\n"
                )

            sys.stderr.flush()

            # ── Sauvegarde depth PNG ──────────────────────────────────────────
            _pts3d_to_depth_png(pts3d_cam, conf, scale, out_depth_path)

            sys.stdout.write("DONE\n")
            sys.stdout.flush()

        except Exception as exc:
            msg = str(exc).replace("\n", " ")
            sys.stderr.write(f"[mapanything_server] ERREUR : {msg}\n")
            sys.stderr.flush()
            sys.stdout.write(f"ERROR: {msg}\n")
            sys.stdout.flush()

    sys.stderr.write("[mapanything_server] stdin fermé, arrêt.\n")
    sys.stderr.flush()


if __name__ == "__main__":
    main()
