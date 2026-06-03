#!/usr/bin/env python3
"""
Test rapide de MapAnythingClient + serveur.
Lance le serveur, envoie 1 frame, vérifie le résultat.

Usage (env cloudspace) :
    conda activate cloudspace
    python tools/test_mapanything_server.py
"""

import os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tiago_integration.mapanything_client import MapAnythingClient

ROOT        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RGB_PATH    = os.path.join(ROOT, "captured_data", "snapshot_20260520_183416_rgb.jpg")
DEPTH_PATH  = os.path.join(ROOT, "captured_data", "snapshot_20260520_183416_depth.png")
OUT_PATH    = "/tmp/ma_test_depth.png"

assert os.path.exists(RGB_PATH),   f"RGB introuvable : {RGB_PATH}"
assert os.path.exists(DEPTH_PATH), f"Depth introuvable : {DEPTH_PATH}"

print(f"RGB   : {RGB_PATH}")
print(f"Depth : {DEPTH_PATH}")
print(f"Out   : {OUT_PATH}")
print()

client = MapAnythingClient(startup_timeout=180.0)
client.start()

try:
    result = client.infer(RGB_PATH, DEPTH_PATH, OUT_PATH)
    print(f"\n[OK] Inférence terminée → {result}")

    depth = cv2.imread(result, cv2.IMREAD_UNCHANGED)
    assert depth is not None, "Impossible de lire le fichier de sortie"
    assert depth.dtype == np.uint16, f"dtype attendu uint16, obtenu {depth.dtype}"
    assert depth.shape == (480, 640), f"shape attendu (480,640), obtenu {depth.shape}"

    valid = depth[depth > 0]
    print(f"Shape  : {depth.shape}")
    print(f"dtype  : {depth.dtype}")
    print(f"Pixels valides : {len(valid)} / {depth.size} ({100*len(valid)/depth.size:.1f}%)")
    if len(valid):
        print(f"Depth  min={valid.min()} mm  max={valid.max()} mm  median={int(np.median(valid))} mm")
    print("\n[SUCCÈS] Serveur map-anything opérationnel.")
finally:
    client.stop()
