# Structure de sortie run_real.py — ce qui est sauvegardé

> Référence stable. Mis à jour : 2026-06-03.
> Contexte : toutes les données ci-dessous survivent à un crash (écriture incrémentale après chaque step).

---

## Répertoire de sortie

Par défaut, `run_real.py` crée automatiquement un répertoire horodaté :

```
Results_frames_magician/<DD>/<MM_HHhMM>/
```

Exemple : `Results_frames_magician/03/06_14h32/` pour un run lancé le 3 juin à 14h32.

Surcharge possible : `--output_dir mon/chemin/` pour pointer ailleurs.

---

## Fichiers générés

```
Results_frames_magician/DD/MM_HHhMM/
├── frame_0000.pt … frame_XXXX.pt   ← captures RGB-D + pose MAGICIAN
├── scan_log.json                    ← poses RTAB-Map + chemins images
├── real_run_summary.json            ← stats run (incrémental, partial=true en cours)
├── decisions_log.json               ← décisions beam search par step (incrémental)
├── imagined_gaussians/              ← PLY imagined gaussians par step
│   ├── step_0000.ply
│   ├── step_0001.ply
│   └── …
├── tsdf_snapshots/                  ← PLY TSDF partiel (si --save_tsdf_every N)
│   ├── tsdf_step_0005.ply
│   └── …
└── frames_cache/                    ← frames synthétiques MAGICIAN (vide en mode réel)
```

---

## Détail de chaque fichier

### `frame_XXXX.pt`

Format PyTorch dict, chargeable avec `torch.load(..., weights_only=False)`.

| Clé | Shape | Description |
|---|---|---|
| `rgb` | (1, H, W, 3) float | Image RGB normalisée [0, 1] |
| `zbuf` | (1, H, W, 1) float | Profondeur en unités MAGICIAN (mètres × 10) |
| `mask` | (1, H, W, 1) bool | True = pixel depth valide |
| `R` | (1, 3, 3) float | Rotation PyTorch3D |
| `T` | (1, 3) float | Translation PyTorch3D |
| `zfar` | float | Profondeur max (unités MAGICIAN) |

Le masque `mask[:, 0:128, :, :]` est mis à False dans `process_real_frame()` pour supprimer l'artefact barre IR Orbbec Astra S.

---

### `scan_log.json`

Liste JSON, une entrée par capture réussie. Écrasé après chaque capture.

```json
[
  {
    "translation": [x, y, z],
    "quaternion": [qx, qy, qz, qw],
    "rgb_path": "/abs/path/snapshot_YYYYMMDD_HHMMSS_rgb.jpg",
    "depth_path": "/abs/path/snapshot_YYYYMMDD_HHMMSS_depth.png",
    "head_joints": {"head_1": 0.001, "head_2": -0.324},
    "pose_source": "fk",
    "commanded_tilt_rad": -0.314
  },
  ...
]
```

Compatible avec `ScanLogCaptureProvider` pour les dry runs et tous les scripts `tools/`.

---

### `real_run_summary.json`

Écrasé après chaque `pose_i++`. `"partial": true` pendant le run, `"partial": false` à la fin.

Champs principaux :

| Champ | Type | Description |
|---|---|---|
| `partial` | bool | true = run en cours ou crashé |
| `pose_i` | int | Dernier step traité |
| `n_poses_visited` | int | Poses effectivement visitées |
| `coverage_evolution` | [float] | Couverture après chaque step |
| `n_nav_success / failed` | int | Compteurs navigation |
| `skipped_poses` | [[int]] | Indices poses passées via [s] ou échec nav |
| `failed_base_keys` | [[float]] | Bases robot blacklistées (x_mag, y_mag, azim) |
| `nav_time / capture_time / beam_search_time` | dict | Stats timing : n, mean_s, min_s, max_s, total_s |
| `total_compute_s` | float | Temps total depuis le début du run |

---

### `decisions_log.json`

Écrasé après chaque step. Un objet par step dans la liste.

```json
[
  {
    "step": 3,
    "n_gaussians": 1842,
    "n_unseen": 734,
    "n_beam_candidates": 12,
    "beam_steps_done": 10,
    "chosen_pose_idx": [2, 1, 0, 1, 2],
    "chosen_pose_magician": [20.1, 0.0, 31.4, 10.0, 90.0],
    "chosen_pose_ros": {
      "x_m": 3.14,
      "y_m": 2.01,
      "theta_deg": 90.0,
      "tilt_deg": -10.0
    },
    "chosen_score": 45.23,
    "t_beam_s": 6.7,
    "nav_result": "success"
  },
  ...
]
```

| Champ | Description |
|---|---|
| `n_gaussians` | Nb total de proxy points avec occ > 0.5 à ce step |
| `n_unseen` | Nb de gaussians jamais vus depuis une pose précédente (novelty < 0.5) |
| `n_beam_candidates` | Nb de poses candidates scorées au dernier beam step |
| `beam_steps_done` | Nb de steps beam search exécutés (0 si mode replay) |
| `chosen_score` | Score de couverture cumulé du meilleur beam |
| `t_beam_s` | Durée du beam search en secondes |
| `nav_result` | `"success"` / `"failed"` / `"skipped_interactive"` |

---

### `imagined_gaussians/step_XXXX.ply`

Un PLY binaire par step, écrit si `imagined_gaussians_dir` est fourni (activé par défaut dans `run_real.py`).

Contient les proxy points avec `occ_prob > 0.5` au moment du beam search.

**Encodage couleur :**

| Couleur | Signification |
|---|---|
| Rouge vif | Novelty ≈ 0 — matière jamais observée (cible du planner) |
| Bleu vif | Novelty ≈ 1 — matière déjà vue depuis une pose précédente |
| Luminosité | Opacity — brillant = certitude élevée (occ ≈ 1), sombre = incertain (occ ≈ 0.5) |

Champs PLY : `x y z` (float32), `red green blue` (uint8), `opacity` (float32).

**Visualiser :**
```bash
conda activate cloudspace
python -c "
import open3d as o3d
pcd = o3d.io.read_point_cloud('Results_frames_magician/DD/MM_HHhMM/imagined_gaussians/step_0005.ply')
o3d.visualization.draw_geometries([pcd])
"
```

---

### `tsdf_snapshots/tsdf_step_XXXX.ply`

Dump du TSDF courant tous les N steps. Activé via `--save_tsdf_every N` (défaut : 0 = désactivé).

Le fichier `tsdf_step_0010.ply` correspond à l'état du TSDF après la navigation et capture du step 10.

Coût : ~2 s par dump (extraction CPU + écriture PLY). Recommandé : `--save_tsdf_every 5` pour un run de 30 poses.

---

## Garanties anti-crash

| Fichier | Écrit quand |
|---|---|
| `frame_XXXX.pt` | Juste après chaque capture réussie |
| `scan_log.json` | Juste après chaque capture réussie (via `_LoggingCaptureFn`) |
| `real_run_summary.json` | Juste après chaque `pose_i += 1` |
| `decisions_log.json` | Juste après la navigation (succès, échec ou skip) |
| `imagined_gaussians/step_XXXX.ply` | Avant la navigation (après le beam search) |
| `tsdf_snapshots/tsdf_step_XXXX.ply` | Juste après la capture du step N |

Si le process est tué entre deux steps, les fichiers du step interrompu peuvent manquer mais tous les steps précédents sont complets.

---

## Rejouer un run avec imagined gaussians

```bash
# Rejouer depuis un scan_log existant et exporter les gaussians
conda activate cloudspace
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log Results_frames_magician/DD/MM_HHhMM/scan_log.json \
  --output_dir /tmp/rerun/ \
  --imagined_gaussians_dir Results_frames_magician/DD/MM_HHhMM/imagined_gaussians/ \
  --n_poses 50
```
