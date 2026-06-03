# MAGICIAN on TIAGo: project notes

> **Règle :** consulter et mettre à jour ce fichier. Les détails sont dans `docs/`.

---

## Table des matières

| Section | Nature |
|---|---|
| [0. Tâches prochain run robot](#0-tâches-à-exécuter-au-prochain-run-robot) | 🔴 Actif |
| [1. Vue d'ensemble](#1-vue-densemble) | Contexte |
| [2. Structure dossiers](#2-structure-des-dossiers) | Référence |
| [3. État maillons + commandes](#3-état-des-maillons--commandes-clés) | 🔴 Actif |
| [4. Constantes calibrées + caméra](#4-constantes-calibrées--caméra) | Référence |
| [5. Navigation — problèmes](#5-navigation--problèmes-et-correctifs) | 🔴 Actif |
| [6. Config scène + REPL + Décisions arch](#6-config-scène--repl--décisions-architecturales) | Référence |
| [7. Index docs/](#7-index-docs) | Navigation |
| [8. --mapanything temps réel](#8-intégration-map-anything-temps-réel----mapanything-2026-06-03) | ⚠️ Implémenté, limité RTX 2070 |
| [9. UniDepth v2 ViT-S — test (2026-06-03)](#9-unidepth-v2-vit-s--test-2026-06-03) | ❌ Artefacts monoculaires au merge |

---

## 0. Tâches à exécuter au prochain run robot

| # | Tâche | But | Commande |
|---|---|---|---|
| **R01** | Identifier qui publie `map → odom` : AMCL ou RTAB-Map | Savoir si les poses TSDF incluent le loop closure RTAB-Map | `rosrun tf tf_echo map odom` OU `rosnode info /rtabmap \| grep publish` |
| **R01 — RÉPONSE PARTIELLE (2026-05-29)** | map→odom publiée par RTAB-Map avec loop closure ✓ | Les poses FK incluent le loop closure. | — |

---

## 1. Vue d'ensemble

**MAGICIAN** : cartographie 3D active autonome. Caméra → next-best-view → couverture maximale.

| Sous-système | Rôle |
|---|---|
| **MACARONS** | ManyDepth + SconeOcc + SconeVis — profondeur + occupation |
| **RaDe-GS** | Rendu Gaussian Splatting |
| **Beam search planner** | Planification next-best-view |

Points d'entrée : `magician_planning.py`, `test_magician_planning.py`.
**Code MAGICIAN original non modifié** — toutes les extensions dans `tiago_integration/` et `tiago_commandes/`.

---

## 2. Structure des dossiers

```
tiago_integration/
├── magician_planning_tiago.py   — compute_magician_trajectory_tiago (drop-in, maillon 4)
├── capture_provider.py          — CaptureResult, RobotCaptureProvider, ScanLogCaptureProvider
├── frame_integration.py         — integrate_capture()
├── testing.py                   — FakeNavigationBridge (dry run / CI)
├── tsdf_fusion.py               — TSDFFusion (GPU/CPU), voxel_deduplicate
├── rtabmap_pose.py              — RtabmapPoseWrapper (TF → extrinsèque 4×4 + R/T PyTorch3D)
├── depth_conversion.py          — png_depth_to_pt()
├── room_scan_manual.py          — Scan manuel REPL → scan_log.json
├── run_dry_run.py               — Dry run complet
├── run_real.py                  — *** Boucle MAGICIAN sur robot réel ***
└── mapanything_client.py        — MapAnythingClient + MapAnythingCaptureFnWrapper (--mapanything)

tiago_commandes/
├── main.py                      — REPL principal
├── magician_bridge.py           — Maillons 1 & 2, MagicianTiagoBridge, head_capture_context
├── calibration_wizard.py        — Wizard interactif calibration
└── telecommande/capture_rgbd_pose.py — capture_rgbd_with_pose_fk()

tools/                           — Post-traitement 3D → voir docs/tools_reference.md

data/scenes/tiago_room/settings.json        — Bornes pièce (4×2.5×6 m)
configs/test/test_tiago_room_config.json
```

---

## 3. État des maillons + commandes clés

| Maillon | Description | État |
|---|---|---|
| **1** | `navigate_to(x, y, theta)` → bool | ✅ Implémenté |
| **2** | Conversion goal MAGICIAN → commande TIAGo | ✅ Implémenté + calibré (2026-05-13) |
| **3** | Conversion depth PNG → format .pt MAGICIAN | ✅ Implémenté |
| **4** | Capture réelle dans la boucle MAGICIAN | ✅ Implémenté + validé dry run (2026-05-19) |
| **5** | Branchement TSDF → `fill_surface_scene` | ✅ Implémenté |
| **FK** | Pose caméra robuste (stabilisation tête + FK explicite) | ✅ Implémenté (2026-05-14) |

### Commandes run

```bash
# Dry run (validation sans robot)
conda activate cloudspace
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log output_scan/13_05_20h40/scan_log.json \
  --output_dir output_dry_run/ --n_poses 5

# Robot réel → output auto dans Results_frames_magician/DD/MM_HHhMM/
conda activate cloudspace
python tiago_integration/run_real.py --host 10.68.0.1 --n_poses 5
# Options utiles :
#   --save_tsdf_every 5   dump PLY TSDF tous les 5 steps
#   --output_dir chemin/  surcharge le répertoire auto
#   --no_interactive      mode autonome total
#   --mapanything         remplace depth Astra par map-anything RGB-only (sensor_range→6m, TSDF off)
#                         ⚠ Requiert GPU ≥ 12 GB VRAM (RTX 2070 7.6 GB insuffisant : MAGICIAN seul = ~6 GB)

# Dry run avec map-anything (pour tester la trajectoire, PA les depths sur RTX 2070)
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log Results_frames_magician/20/05_18h33/scan_log.json \
  --output_dir output_dry_run_mapanything/ \
  --mapanything --no_interactive --n_poses 10
```

### Contrôles interactifs run_real.py

| Touche | Action |
|---|---|
| `[ENTRÉE]` | Confirmer → navigation + capture (`pose_i++`) |
| `[s]` | Passer → PAS de nav/capture, `pose_i++`, pose blacklistée pour ce run. Diffère de l'échec nav : `_failed_base_keys` NON mis à jour → autres orientations à cette position restent proposables |
| `[v]` | Voir nuage → Open3D (bloquant) |
| `[q]` | Quitter proprement → génère PLY + mesh |

### Fichiers de sortie (tous survivent à un crash)

| Fichier | Contenu |
|---|---|
| `frame_XXXX.pt` | RGB-D + pose MAGICIAN |
| `scan_log.json` | Poses RTAB-Map + chemins images (incrémental) |
| `real_run_summary.json` | Stats, coverage, skipped_poses, failed_base_keys (`partial: true` en cours) |
| `decisions_log.json` | Décisions beam search par step |
| `imagined_gaussians/step_XXXX.ply` | Proxy points colorés rouge/bleu par novelty |
| `tsdf_snapshots/tsdf_step_XXXX.ply` | PLY TSDF périodique (si `--save_tsdf_every N`) |

→ Format détaillé : [docs/run_real_output_structure.md](docs/run_real_output_structure.md)

### Bug beam search — pose dupliquée (correctif 2026-05-21)

Le beam search proposait deux fois la même pose en bord de grille (clamping → pose courante = son propre voisin). **Correctif :** `torch.equal(row, beam['current_pose_idx'])` en tête de boucle candidate dans `magician_planning_tiago.py`.
→ [docs/beam_search_duplicate_pose_bug.md](docs/beam_search_duplicate_pose_bug.md)

---

## 4. Constantes calibrées + caméra

### Constantes calibrées (2026-05-13 — sur TIAGo réel)

| Constante | Valeur | Note |
|---|---|---|
| `AXIS_CONVENTION` | `'ZX'` | Z_mag→x_ROS, X_mag→y_ROS |
| `CAMERA_HEIGHT_M` | `1.1929 m` | TF /base_footprint→/xtion_depth_optical_frame (z) |
| `CAMERA_OFFSET_X_M` | `0.1852 m` | TF offset x |
| `CAMERA_OFFSET_Y_M` | `0.1013 m` | TF offset y |
| `HEAD_TILT_SIGN` | `-1` | +0.3 rad → tête monte → signe inversé |

Calibration via `calibration_wizard.py`. Relancer si : config matérielle modifiée, nouvelle pièce.

### Caméra — Orbbec Astra S

| Paramètre | Valeur |
|---|---|
| FX / FY | 521.82 / 521.83 |
| CX / CY | 331.75 / 236.73 |
| Depth format | PNG uint16, mm, `DEPTH_SCALE=1000` |
| Artefact IR | Masque `y=0–127` (`--mask-rows 0 128`) |
| Portée effective | ~3 m (bruit > 3 m) |

**Important :** `IMREAD_UNCHANGED` critique pour les 16 bits depth.

---

## 5. Navigation — problèmes et correctifs

### Précision mesurée (2026-05-13)
`go 1 1 0` → réel `0.859 0.927 -0.002` → erreur ~14 cm X, ~7 cm Y. Tolérable (grille ~60-70 cm).

### Drift AMCL (mesuré 2026-05-19)
**3-7 cm de drift positionnel par appel `go`**. Plans dédoublés visibles (~7-10 cm sur un mur à 2 m).

**Règle critique room_scan_manual :** utiliser `turn` + `capture` au lieu de plusieurs `go` pour multi-angles au même point :
```
Scan> go 0 0 0    ← une seule navigation
Scan> capture     ← yaw=0°
Scan> turn -30    ← cmd_vel, pas de drift AMCL
Scan> capture     ← yaw=-30°
```

### Poses inaccessibles
Sur échec nav → `_skipped_poses` + `_failed_base_keys` (même position robot = toutes orientations exclues). `pose_i` non incrémenté → `--n_poses N` = N captures réussies.

### AMCL après redémarrage robot
AMCL initialise à une pose incorrecte. **Fix systématique avant le premier `go` :** `Scan> pose 0 0 0`

### Head manager — commandes
```bash
rosservice call /pal_startup_control/stop "{app: head_manager}"
rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"
# NE PAS FAIRE : rosnode kill /pal_head_manager → casse /mm11 → navigation morte
```

→ Services autonomes complets + modules non exploités : [docs/tiago_services_modules.md](docs/tiago_services_modules.md)
→ Maillons 1 & 2 détaillés : [docs/bridge_magician_tiago.md](docs/bridge_magician_tiago.md)
→ Capture FK : [docs/capture_fk.md](docs/capture_fk.md)

---

## 6. Config scène + REPL + Décisions architecturales

### Configuration scène réelle

**Fichiers générés par `room_settings_generator.py` (2026-05-12) :**
- `data/scenes/tiago_room/settings.json` — bornes pièce 4×2.5×6 m, `visibility_ratio=1.0`
- `configs/test/test_tiago_room_config.json`

**Convention :** `x_min/x_max` en mètres physiques (× 10 à la lecture MAGICIAN). MAGICIAN X_mag = largeur (= ROS y), Z_mag = longueur (= ROS x).

### Commandes REPL main.py

| Commande | Description |
|---|---|
| `m2_demo` | Affiche la table de conversion Maillon 2 |
| `m2_goto X Y Z elev azim` | Exécute un goal MAGICIAN sur TIAGo |
| `g X Y theta` | Navigue manuellement + capture + marque pose MAGICIAN (2026-05-20) |

### Décisions architecturales clés

- Code MAGICIAN original non modifié — extensions dans `tiago_integration/` uniquement
- RTAB-Map comme source de pose — loop closure déjà intégré
- TSDF borné — remplace le `vstack` + reset aléatoire de `fill_surface_scene`
- `voxel_deduplicate` insuffisant seul — ne résout pas le reset ni la croissance mémoire
- KISS-ICP écarté — LiDAR only, incompatible RGB-D
- Proxy coverage metric — quand pas de mesh GT : fraction poses visitées / total
- **TSDF inutile pour map-anything** — biais systématiques → floute au lieu de nettoyer (voir P03)

---

## 8. Intégration map-anything temps réel — `--mapanything` (2026-06-03)

### Objectif

Remplacer la depth Astra (barre IR, portée 3 m) par une depth map-anything RGB-only (90 % pixels valides, portée ~6 m) **pendant le run robot**, pour que MAGICIAN planifie sur des données plus riches.

### Architecture

```
run_real.py  (env cloudspace, Python 3.9)
└── MapAnythingCaptureFnWrapper
    └── appelle MapAnythingClient.infer() après chaque capture
        └── envoie RGB + depth Astra → mapanything_server.py (subprocess)
                                         (env mapanything, Python 3.11)
                                         → pts3d_cam RGB-only
                                         → scale via pixels Astra valides
                                         → depth PNG uint16 mm 640×480
```

**Fichiers :**

| Fichier | Rôle |
|---|---|
| `tools/mapanything_server.py` | Serveur stdin/stdout — charge le modèle une fois, répond aux requêtes frame par frame |
| `tiago_integration/mapanything_client.py` | `MapAnythingClient` (gestion sous-processus) + `MapAnythingCaptureFnWrapper` (enveloppe capture_fn) |
| `tools/test_mapanything_server.py` | Test standalone : 1 frame → vérifie depth PNG valide |

**Protocole serveur :**
- stdin : `{rgb_path}\t{astra_depth_path}\t{out_depth_path}\n`
- stdout : `READY\n` au démarrage, puis `DONE\n` ou `ERROR: …\n` par frame
- stderr : logs détaillés (scale, anchors) → visible dans le terminal parent

**Usage :**
```bash
# Avec map-anything (sensor_range automatiquement à 60=6m, TSDF désactivé)
conda activate cloudspace
python tiago_integration/run_real.py --host 10.68.0.1 --n_poses 5 --mapanything

# run_dry_run.py supporte aussi --mapanything pour tester sans robot
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log Results_frames_magician/20/05_18h33/scan_log.json \
  --output_dir output_dry_run_mapanything/ \
  --mapanything --no_interactive --n_poses 10

# Test standalone du serveur (vérifie que le modèle charge et infère correctement)
conda activate cloudspace
python tools/test_mapanything_server.py
```

**Comportement quand MA échoue :** fallback automatique vers la depth Astra originale — le run ne crashe pas.

**Scale estimation :** `scale = median(Z_astra[valide] / Z_ma_resized[valide])` sur les pixels Astra hors barre IR (rows ≥ 128), Astra > 0, MA > 0. Fallback sur le scale de la frame précédente si < 20 ancres.

### ⚠️ Contrainte matérielle — RTX 2070 (7.6 GB VRAM) insuffisant

**Le flag `--mapanything` est implémenté et fonctionnel, mais ne fonctionne PAS sur le RTX 2070 de tiago-Alienware-m15.**

| | VRAM |
|---|---|
| MAGICIAN (SconeOcc + SconeVis + ManyDepth + mémoire scènes d'entraînement) | **~6–7 GB** |
| Map-anything (DINOv2 ViT-G/14, float32) — peak pendant l'inférence | **~4.9 GB** |
| RTX 2070 total | **7.6 GB** |

MAGICIAN seul occupe déjà ~6 GB. Quand map-anything essaie de charger son modèle sur GPU pour l'inférence → OOM. Le run continue grâce au fallback Astra, mais **map-anything n'injecte jamais ses depths**.

**Pourquoi MAGICIAN prend autant de VRAM :** MAGICIAN charge en mémoire GPU les frames des scènes d'entraînement (eiffel, bridge, 5 frames × 2 scènes × haute résolution) + les 3 modèles neuronaux + les buffers 3DGS. Le rasterizer 3DGS (RaDe-GS) est un kernel CUDA qui exige que les tenseurs Gaussiens soient sur GPU → impossible de simplement déplacer MAGICIAN sur CPU.

**Pour que `--mapanything` fonctionne réellement :** GPU avec **≥ 12 GB VRAM** (RTX 3090 24 GB, A100 40 GB, RTX 4090 24 GB). Avec assez de VRAM, le swap CPU↔GPU du modèle map-anything (déjà implémenté dans le serveur) libère le GPU entre chaque inférence et laisse MAGICIAN travailler normalement.

**Résultat du test sur RTX 2070 (2026-06-03) :**
- Serveur standalone : ✅ fonctionne (scale=0.933, 90.6% pixels valides, 278k/307k px)
- Dry run avec `--mapanything` : ✅ se termine sans crash, fallback Astra sur chaque frame
- Injection effective des depths MA dans MAGICIAN : ❌ OOM à chaque frame sur RTX 2070

---

## 9. UniDepth v2 ViT-S — test (2026-06-03)

**Contexte :** après l'échec de `--mapanything` sur RTX 2070 (OOM), exploration d'un modèle de depth monoculaire métrique plus léger pour tourner en temps réel à côté de MAGICIAN.

**Modèle :** `lpiccinelli/unidepth-v2-vits14` (HuggingFace) — DINOv2 ViT-S/14, ~200 MB VRAM, pure PyTorch standard.

**Résultat test sur `snapshot_20260520_193047_rgb.jpg` :**
- 240k pts/frame (vs ~90k Astra filtrée) ✅
- Portée jusqu'à 7.4m ✅
- 100% pixels couverts (monoculaire) ✅
- **Problème : le modèle invente les pixels qu'il ne voit pas** — au merge inter-frames (TSDF ou concaténation), les zones occluses d'une frame apparaissent dans une autre frame avec une géométrie incohérente → artefacts ❌

**Conclusion :** même problème fondamental que map-anything monoculaire (section pipelines_3d.md). La prédiction monoculaire ne peut pas savoir ce qui est réellement derrière un mur ou derrière un objet → bruit systématique au merge. Non adapté pour TSDF ou planification MAGICIAN.

**Script réutilisable (Mac CPU et Linux GPU) :** `tools/test_unidepth.py`

```bash
# Installation (une seule fois par env)
pip install "git+https://github.com/lpiccinelli-eth/UniDepth.git" --no-deps
pip install einops timm huggingface-hub wandb

# Lancer (GPU auto si CUDA dispo, sinon CPU)
python tools/test_unidepth.py <image_rgb.jpg> --out_dir ~/Desktop/ply_compare/
# Options : --depth_max 6.0 | --conf_percentile 80 | --cpu
# Modèle mis en cache ~/.cache/huggingface/ (~350 MB, téléchargé automatiquement)
```

**VRAM estimée ViT-S :** ~200 MB → 6 (MAGICIAN) + 0.2 = 6.2 GB < 7.6 GB (RTX 2070) → tiendrait en VRAM, mais inutile vu le problème monoculaire.

---

## 7. Index docs/

| Fichier | Contenu |
|---|---|
| [beam_search_duplicate_pose_bug.md](docs/beam_search_duplicate_pose_bug.md) | Analyse + correctif bug pose dupliquée |
| [bridge_magician_tiago.md](docs/bridge_magician_tiago.md) | Maillons 1 & 2 — internals head_capture_context |
| [capture_fk.md](docs/capture_fk.md) | Capture FK — analyse déplacement caméra, convention tilt |
| [cicp_pipeline.md](docs/cicp_pipeline.md) | Pipeline CICP archivé (ICP diverge < 15 cm) |
| [depth_bar_artifact.md](docs/depth_bar_artifact.md) | Artefact barre IR Astra S — analyse complète |
| [linux_gpu_setup.md](docs/linux_gpu_setup.md) | Setup tiago-Alienware-m15 (RTX 2070, CUDA 12.1) |
| [maillon4_capture_architecture.md](docs/maillon4_capture_architecture.md) | Architecture capture réelle dans la boucle |
| [pipelines_3d.md](docs/pipelines_3d.md) | **P01 (MASt3R), P02 (MapAnything), P03 (pts3d_cam), imagined gaussians** |
| [reconstruction_quality.md](docs/reconstruction_quality.md) | Best practices reconstruction TSDF |
| [run_real_output_structure.md](docs/run_real_output_structure.md) | Format détaillé fichiers de sortie run_real.py |
| [tiago_services_modules.md](docs/tiago_services_modules.md) | Services autonomes TIAGo + modules non exploités |
| [tools_reference.md](docs/tools_reference.md) | **Référence complète scripts tools/ + options** |
