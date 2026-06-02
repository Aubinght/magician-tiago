# MAGICIAN on TIAGo: project notes

> Ce fichier est le carnet du projet, partagé entre machines.
> **Toujours consulter et mettre à jour ce fichier**.
> Les détails stables sont archivés dans `docs/` — liens dans chaque section concernée.

---

## Table des matières

| # | Section | Nature |
|---|---|---|
| **0** | [Tâches prochain run robot](#0-tâches-à-exécuter-au-prochain-run-robot) | 🔴 Actif |
| **1** | [Vue d'ensemble](#1-vue-densemble-du-projet) | Contexte |
| **2** | [Structure dossiers](#2-intégration-tiago--vue-densemble) | Référence |
| **3** | [État maillons + commandes](#3-état-des-maillons-2026-05-19) | 🔴 Actif |
| **4** | [Maillons 1 & 2 — bridge](#4-maillons-1--2--magician_bridgepy) | Référence → `docs/` |
| **4b** | [Maillon 4 — capture réelle](#4b-maillon-4--capture-réelle-dans-la-boucle-magician-2026-05-16) | Référence → `docs/` |
| **5** | [Constantes calibrées](#5-constantes-calibrées-2026-05-13--sur-tiago-réel) | Référence |
| **6** | [Caméra](#6-caméra) | Référence |
| **7** | [CICP abandonné](#7-pipeline-cicp--archivé) | Archive → `docs/` |
| **8** | [Capture FK](#8-capture-fk--capture_rgbd_with_pose_fk) | Référence → `docs/` |
| **9** | [Navigation](#9-navigation--précision-et-problèmes) | 🔴 Actif |
| **9b** | [Bug beam search — pose dupliquée](#9b-bug-beam-search--pose-dupliquée-2026-05-21) | Correctif |
| **10** | [Services autonomes TIAGo](#10-services-autonomes-tiago--état-2026-05-19) | Référence |
| **11** | [Scripts post-traitement 3D](#11-scripts-post-traitement-3d-tools) | Référence |
| **11b** | [Qualité reconstruction](#11b-qualité-reconstruction--résumé) | Résumé → `docs/` |
| **11d** | [Pipeline P01 — MASt3R pose refinement](#11d-pipeline-p01--raffinement-de-pose-via-mast3r-2026-05-29) | ❌ Archivé (voir résultats) |
| **11e** | [Pistes RGB-only point cloud](#11e-pistes-rgb-only-point-cloud--post-p01) | ⏳ À explorer |
| **11f** | [Pipeline P02 — MapAnything depth completion](#11f-pipeline-p02--depth-completion-via-mapanything) | ⏳ En cours (comparaison rapide) |
| **11h** | [Structure sortie run_real.py](#11h-structure-de-sortie-run_realpy--2026-06-03) | Référence → `docs/` |
| **12** | [Modules non exploités](#12-modules-tiago-disponibles-non-exploités-pistes-futures) | Pistes futures |
| **13** | [Config scène réelle](#13-configuration-scène-réelle) | Référence |
| **14** | [Commandes REPL](#14-commandes-repl-mainpy) | Référence |
| **15** | [Décisions architecturales](#15-décisions-architecturales-clés) | Référence |
| **16** | [Setup Linux GPU](#16-setup-linux-gpu--archivé) | Archive → `docs/` |

---

## 0. Tâches à exécuter au prochain run robot

> Habitude : toute question qui ne peut être résolue qu'avec le robot connecté est listée ici.
> Une fois exécutée, déplacer la tâche dans la section concernée avec le résultat observé.

| # | Tâche | But | Commande / méthode |
|---|---|---|---|
| **R01** | Identifier qui publie `map → odom` : AMCL ou RTAB-Map | Savoir si les poses TSDF incluent déjà le loop closure RTAB-Map (auquel cas `RtabmapPoseWrapper` est correct tel quel) ou si on perd la correction de drift | `rosrun tf tf_echo map odom` (regarder le champ `broadcaster`) **OU** `rosnode info /rtabmap \| grep publish` |
| **R01 — RÉPONSE PARTIELLE (2026-05-29)** | map→odom publiée par RTAB-Map avec loop closure ✓ | Les poses FK incluent donc le loop closure. P01 est quand même lancé pour tester si MASt3R améliore la cohérence locale résiduelle. | — |

---

## 1. Vue d'ensemble du projet

**MAGICIAN** (*Efficient Long-Term Planning with Imagined Gaussians for Active Mapping*) est un système de cartographie 3D active autonome. Une caméra explore des scènes et planifie des trajectoires "next-best-view" pour maximiser la couverture 3D.

### Trois sous-systèmes principaux

| Sous-système | Rôle |
|---|---|
| **MACARONS** | ManyDepth + SconeOcc + SconeVis — prédiction de profondeur et occupation |
| **RaDe-GS** | Rendu Gaussian Splatting |
| **Beam search planner** | Planification next-best-view |

Points d'entrée : `magician_planning.py`, `test_magician_planning.py`.

---

## 2. Intégration TIAGo — Vue d'ensemble

Le projet adapte MAGICIAN pour un robot TIAGo réel. Le code MAGICIAN original n'est **pas modifié** — toutes les extensions sont dans `tiago_integration/` et `tiago_commandes/`.

### Structure des dossiers ajoutés

```
tiago_integration/
├── magician_planning_tiago.py        — compute_magician_trajectory_tiago (drop-in, maillon 4)
├── capture_provider.py               — CaptureResult, RobotCaptureProvider, ScanLogCaptureProvider
├── frame_integration.py              — integrate_capture() : CaptureResult → TSDF + .pt
├── testing.py                        — FakeNavigationBridge (dry run / CI)
├── tsdf_fusion.py                    — TSDFFusion (GPU/CPU), voxel_deduplicate
├── rtabmap_pose.py                   — RtabmapPoseWrapper (TF → extrinsèque 4×4 + R/T PyTorch3D)
├── depth_conversion.py               — png_depth_to_pt() : PNG uint16 → format .pt MAGICIAN
├── room_scan_manual.py               — Scan manuel REPL → scan_log.json
├── run_dry_run.py                    — Dry run complet (FakeNavigationBridge + ScanLog)
└── run_real.py                       — *** Boucle MAGICIAN sur robot réel (2026-05-19) ***

tiago_commandes/
├── main.py                           — REPL principal (SSH + commandes interactives)
├── magician_bridge.py                — Maillons 1 & 2, MagicianTiagoBridge, head_capture_context
├── calibration_wizard.py             — Wizard interactif de calibration
└── telecommande/capture_rgbd_pose.py — capture_rgbd_with_pose_fk() ← méthode par défaut

tools/
├── make_mesh_from_scan.py            — Mesh Poisson depuis scan_final.ply
├── refusion_hires.py                 — Re-fusion TSDF haute résolution depuis scan_log.json
├── correct_and_refuse.py             — Correction poses par détection sol + re-fusion
├── build_viewer.py                   — Viewer frame-par-frame : nuage + trajectoire + image RGB (Open3D GUI)
├── visualize_run.py                  — Visualisation statique trajectoire + nuage (Open3D legacy)
└── generate_video.py

data/scenes/tiago_room/settings.json          — Bornes pièce (4×2.5×6 m), grilles, start pos
configs/test/test_tiago_room_config.json
```

---

## 3. État des maillons (2026-05-19)

| Maillon | Description | État |
|---|---|---|
| **1** | `navigate_to(x, y, theta)` → bool | **Implémenté** — `magician_bridge.py` |
| **2** | Conversion goal MAGICIAN → commande TIAGo | **Implémenté + calibré** (2026-05-13) |
| **3** | Conversion depth PNG → format .pt MAGICIAN | **Implémenté** — `depth_conversion.py` |
| **4** | Capture réelle dans la boucle MAGICIAN | **Implémenté + validé dry run** (2026-05-19) |
| **5** | Branchement TSDF → `fill_surface_scene` | **Implémenté** — `magician_planning_tiago.py` |
| **FK** | Pose caméra robuste (stabilisation tête + FK explicite) | **Implémenté** (2026-05-14) |

**Priorité actuelle : test robot réel** — `run_real.py` prêt (2026-05-19), lancer depuis la machine Linux.

```bash
# Dry run (validation sans robot)
conda activate cloudspace
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log output_scan/13_05_20h40/scan_log.json \
  --output_dir output_dry_run/ \
  --n_poses 5

# Robot réel (depuis machine Linux sur le même réseau que TIAGo)
# → output auto-généré dans Results_frames_magician/DD/MM_HHhMM/
conda activate cloudspace
python tiago_integration/run_real.py \
  --host 10.68.0.1 \
  --n_poses 5
# Options utiles :
#   --save_tsdf_every 5  → dump PLY TSDF tous les 5 steps dans tsdf_snapshots/
#   --output_dir chemin/ → surcharge le répertoire auto-généré
#   --no_interactive     → mode autonome total (pas de confirmation)
# interactive=True par défaut :
#   [ENTRÉE] confirmer → navigation + capture (pose_i++)
#   [s]      passer   → PAS de navigation, PAS de capture, pose_i++ quand même,
#                       pose blacklistée (_skipped_poses) pour ce run uniquement.
#                       Différence vs échec nav : _failed_base_keys n'est PAS mis à jour
#                       → les autres orientations à la même position robot restent proposables.
#   [v]      voir nuage → ouvre Open3D (bloquant jusqu'à fermeture fenêtre)
#   [q]      quitter   → arrêt propre, génère PLY + mesh
# À la fin : génère automatiquement scan_final_hires_v02cm.ply + mesh dans output_dir/

# Structure de sortie (tous les fichiers survivent à un crash) :
#   frame_XXXX.pt          ← captures RGB-D + pose MAGICIAN
#   scan_log.json          ← poses RTAB-Map + chemins images (incrémental)
#   real_run_summary.json  ← stats + skipped_poses + failed_base_keys (incrémental)
#   decisions_log.json     ← décisions beam search par step (incrémental)
#   imagined_gaussians/    ← PLY gaussians avant chaque navigation
#   tsdf_snapshots/        ← PLY TSDF périodique (si --save_tsdf_every N)
```

→ Format détaillé de chaque fichier : [docs/run_real_output_structure.md](docs/run_real_output_structure.md)

---

## 4. Maillons 1 & 2 — magician_bridge.py

### Maillon 1 — `navigate_to(client, x, y, theta_rad, timeout_s)` → bool
Wrapper Python autour de MoveBase ROS 1. Envoie le goal via SSH, bloque jusqu'à SUCCEEDED/ABORTED/timeout.

### Maillon 2 — `magician_goal_to_tiago(pose)` → TiagoGoal
Convertit `[X_mag, Y_mag, Z_mag, elev_deg, azim_deg]` (unités internes MAGICIAN) en `(x_ros, y_ros, theta_ros, head_tilt_rad)`.

**Formule (AXIS_CONVENTION = 'ZX') :**
```python
x_ros        = Z_mag / 10.0
y_ros        = X_mag / 10.0
theta        = deg2rad(azim_deg)
head_tilt    = HEAD_TILT_SIGN × deg2rad(elev_deg)  # HEAD_TILT_SIGN = -1
```

### `MagicianTiagoBridge(client)`
Agrège les fonctions. `bridge.execute_goal(magician_pose)` → **navigation seule**.

**Attribut `last_goal`** : après chaque `execute_goal()`, `bridge.last_goal` contient le `TiagoGoal` exécuté → permet de récupérer `head_tilt_rad` pour la capture suivante.

### `head_capture_context(client, tilt_rad, pan_rad=0.0)` — context manager
Séquence atomique : disable head_manager → set_head_tilt → capture → retour neutre → restart.
```python
with head_capture_context(client, tilt_rad):
    result = capture_and_integrate(...)
```
→ Détails internes + raison du disable/restart : [docs/bridge_magician_tiago.md](docs/bridge_magician_tiago.md)

---

## 4b. Maillon 4 — Capture réelle dans la boucle MAGICIAN (2026-05-16)

### Architecture

```
AVANT LA BOUCLE
  capture_fn(None)                        ← ScanLogCaptureProvider ou RobotCaptureProvider
      → CaptureResult {rgb_path, depth_path, translation, quaternion}
      → integrate_capture()
          → RtabmapPoseWrapper.get_pytorch3d_RT()  → R, T  (pour .pt)
          → RtabmapPoseWrapper.get_extrinsic()     → extrinsic_4x4  (pour TSDF)
          → TSDFFusion.integrate()
          → png_depth_to_pt()  → frame_0000.pt

ITÉRATION i
  process_real_frame(frame_i.pt)          ← torch.load + extraction depth/RGB/R/T
  _process_frame()                        ← compute_partial_point_cloud + proxy
  … mise à jour scène MAGICIAN …
  … beam search → next_pose …
  [si interactive=True] → confirmation utilisateur [ENTRÉE/s/q]
  bridge.execute_goal(next_pose)          ← navigation (ou FakeNavigationBridge)
  if success:
      camera.update_camera(next_idx)
      capture_fn(bridge.last_goal.head_tilt_rad)  → CaptureResult
      integrate_capture()  → frame_i+1.pt         ← prête pour itération i+1
```

Mode simulation (inchangé) : quand `bridge=None` ou `capture_fn=None` → `process_simulation_frame()` (identique à l'original).

Sans mesh GT : `current_cov = n_poses_visitées / total_poses_grille` (proxy mécanique).

→ Modules et rôles, convention PyTorch3D R/T, état de validation : [docs/maillon4_capture_architecture.md](docs/maillon4_capture_architecture.md)

---

## 5. Constantes calibrées (2026-05-13 — sur TIAGo réel)

| Constante | Valeur | Note |
|---|---|---|
| `AXIS_CONVENTION` | `'ZX'` | Z_mag→x_ROS, X_mag→y_ROS |
| `CAMERA_HEIGHT_M` | `1.1929 m` | TF /base_footprint→/xtion_depth_optical_frame (z) |
| `CAMERA_OFFSET_X_M` | `0.1852 m` | TF offset x |
| `CAMERA_OFFSET_Y_M` | `0.1013 m` | TF offset y |
| `HEAD_TILT_SIGN` | `-1` | +0.3 rad → tête monte → signe inversé |

Calibration via `calibration_wizard.py`. Relancer si : config matérielle modifiée, nouvelle pièce, doute.

**À faire :** relancer `room_settings_generator.py` après avoir mis à jour `CAMERA_HEIGHT_M = 1.1929 m` dans ce script.

---

## 6. Caméra

**Modèle :** Orbbec Astra S (probablement) — ce qui compte ce sont les intrinsèques vérifiées.

| Paramètre | Valeur |
|---|---|
| FX | 521.82 |
| FY | 521.83 |
| CX | 331.75 |
| CY | 236.73 |
| Depth format | PNG uint16, mm, `DEPTH_SCALE=1000` |

**Important :** `IMREAD_UNCHANGED` critique pour préserver les 16 bits depth. Ne jamais projeter des points monde avec les intrinsèques sans passer d'abord par l'extrinsèque.

---

## 7. Pipeline CICP — archivé

Prototype `fusion_cicp.py` abandonné. ICP diverge sur déplacements < 15 cm (fitness 0.18–0.34).

→ Détails complets : [docs/cicp_pipeline.md](docs/cicp_pipeline.md)

---

## 8. Capture FK — capture_rgbd_with_pose_fk()

**Fichier :** `tiago_commandes/telecommande/capture_rgbd_pose.py`

Remplace `capture_rgbd_with_pose()` comme méthode par défaut dans `RoomScanner`.

**Apports :**
- Attend que `head_2_joint` soit stable à l'angle commandé ± 0.02 rad pendant 100 ms → résout les frames tz aberrants (frames 08, 09, 17 session 13_05_20h40)
- Pose = `T_map_cam = T_map_base @ T_base_cam` (deux lookups TF séparés)
- Log `head_joints` + `commanded_tilt_rad` dans `scan_log.json` pour audit
- `head_tilt_rad=None` → pas d'attente (capture REPL manuelle)

### Convention head tilt — CONFIRMÉE 2026-05-19 par FK

- `head_2_joint` **positif** → tête **monte** ; **négatif** → tête **descend**
- `HEAD_TILT_SIGN = -1` dans `magician_bridge.py` : MAGICIAN `elev_deg > 0` (regard bas) → joint négatif ✓
- `room_scan_manual` : `head_tilt_deg` positif = vers le haut (convention TIAGo native)
- Le neutre réel du robot : head_2 ≈ −0.015 rad (pas exactement 0)

**FK translation réévalué (2026-05-21) :** déplacement physique caméra (~9-10 cm) quand la tête tourne → comportement géométriquement correct, pas une erreur FK. À re-vérifier sur position fixe sans navigation intermédiaire.
→ Analyse complète : [docs/capture_fk.md](docs/capture_fk.md)

**Workaround conservé par précaution :** `refusion_hires.py --max-tilt-deg 10` (comparaison sans tilt = même qualité, couverture moindre — voir section 11b).

---

## 9. Navigation — précision et problèmes

### Précision mesurée (2026-05-13)
`go 1 1 0` → réel `0.859 0.927 -0.002` → erreur ~14 cm X, ~7 cm Y.
Tolérable : pas de confusion de cellule MAGICIAN (grille ~60-70 cm >> 14 cm).

### Drift AMCL par navigation — MESURÉ 2026-05-19

**3-7 cm de drift positionnel par appel `go`** (navigation MoveBase). Impact : plans dédoublés visibles (~7-10 cm d'écart sur un mur à 2 m).

**Règle critique pour room_scan_manual :** utiliser `turn` + `capture` au lieu de plusieurs `go` pour multi-angles au même point :
```
Scan> go 0 0 0    ← une seule navigation
Scan> capture     ← yaw=0°
Scan> turn -30    ← cmd_vel, pas de drift AMCL
Scan> capture     ← yaw=-30°
```

**Risque sur runs longs (>20 poses) :** drift cumulatif potentiel >15 cm. Fix prioritaire : vérifier si RTAB-Map loop closure corrige déjà le drift (→ tâche R01 section 0).

### goto vs goto_safe — différences structurelles

`goto` : `send_goal → wait_for_result`. Simple.

`goto_safe` : trois différences critiques :
1. `set_pal_safety(False)` avant le goal
2. `safe_dist` (défaut 0.15 m) — obstacle pendant nav → goal annulé + recul
3. PREFLIGHT `make_plan tolerance=0.1` — exit silencieux si pas de plan global

**Fixes appliqués (2026-05-16) :** `head_cb` désactivé dans `goto_safe.py`. `STOPPED_BY_OBSTACLE` → pas de capture, `return False`.

### Poses inaccessibles — solutions

**Implémentée (2026-05-19) :** sur échec nav → `_skipped_poses` + `_failed_base_keys` (même position robot = toutes orientations exclues). `pose_i` non incrémenté → `--n_poses N` = N captures réussies.

**Futures :** blacklist via `camera.pose_is_occupied`, ou capturer depuis position réelle si goal manqué.

---

## 9b. Bug beam search — pose dupliquée (2026-05-21)

Le beam search proposait deux fois de suite la même pose quand la pose courante est aux bords de la grille : le clamping de `get_neighboring_poses()` génère la pose courante comme son propre voisin, et le fallback visited de `get_valid_neighbors()` la retourne comme candidate.

**Correctif :** un `torch.equal(row, beam['current_pose_idx'])` ajouté en tête de la boucle candidate dans `magician_planning_tiago.py`.

→ Analyse complète : [docs/beam_search_duplicate_pose_bug.md](docs/beam_search_duplicate_pose_bug.md)

---

## 10. Services autonomes TIAGo — état 2026-05-19

### Head manager — ⚠ PARTIELLEMENT RÉSOLU

**Solution implémentée :** `head_capture_context` + `_pal_startup_call` dans `magician_bridge.py`.

```bash
# Stop (confirmé fonctionnel)
rosservice call /pal_startup_control/stop "{app: head_manager}"
# Start
rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"
```

**À NE PAS FAIRE :**
- `rosnode kill /pal_head_manager` — casse `/mm11` → navigation morte jusqu'au restart physique
- `python3 /tmp/script.py` sans sourcer `/opt/pal/gallium/setup.bash`
- Le champ s'appelle `app` (pas `name`)

### AMCL — recalibration après redémarrage robot

Après chaque redémarrage, AMCL initialise à une pose incorrecte.
**Fix systématique avant le premier `go` :** `Scan> pose 0 0 0`

### Autres services autonomes potentiellement actifs
- **Face tracking** : nœud MediaPipeRos (non investigué)
- **Person following** : navigation autonome si activé (non investigué)
- **`pal_base_safety`** : géré dans `goto_safe.py`

→ Voir `tiago_commandes/TIAGO_SERVICES.md` pour la liste complète.

---

## 11. Scripts post-traitement 3D (tools/)

**Génération automatique à la fin de `run_real.py` :**
→ re-fusion TSDF 2 cm → `output_dir/scan_final_hires_v02cm.ply`
→ mesh Poisson depth=7, quantile=0.15 → `output_dir/scan_final_hires_v02cm_mesh.ply`

**`real_run_summary.json` — sauvegarde incrémentale :** écrasé après chaque `pose_i += 1`. `"partial": true` en cours, `"partial": false` à la fin.

**`tools/make_mesh_from_scan.py`** — Mesh Poisson depuis un PLY existant
```bash
python3 tools/make_mesh_from_scan.py \
  output_scan/scan_final.ply \
  --depth 7 --density-quantile 0.35 --std-ratio 1.5 --no-view \
  --output output_scan/scan_final_mesh.ply
```

**`tools/refusion_hires.py`** — Re-fusion TSDF haute résolution
```bash
python3 tools/refusion_hires.py scan_log.json \
  --voxel 0.01 --depth-max 3.0 --mask-rows 0 128 --no-mesh --no-view
# Options : --voxel | --depth-max | --mask-rows R1 R2 | --max-tilt-deg | --max-frames N | --no-mesh | --no-view
```

**`tools/correct_and_refuse.py`** — Correction poses par détection sol + re-fusion
```bash
conda activate cloudspace && python tools/correct_and_refuse.py output_scan/scan_log.json --no-view
```

**`tools/generate_video.py`** — Vidéo orbite 360° depuis un PLY (fond blanc, éclairage désactivé)
```bash
# Depuis un dossier (cherche scan_final_hires_v01cm.ply automatiquement)
python3 tools/generate_video.py output_scan/13_05_20h40/
# Depuis un fichier PLY direct (--input)
python3 tools/generate_video.py \
  --input "Results_frames_magician/20/05_18h33/s_BEST_scan_final_hires_v01cm_dmax30dm_norows0-128.ply"
# Options : --frames 900 | --fps 30 | --width/--height | --elevation 10 | --point-size 2.0 | --output
```

**`tools/generate_video_build.py`** — Vidéo de reconstruction progressive avec orbite caméra
Charge `scan_log.json`, accumule le nuage frame par frame, dessine la trajectoire bleu→rouge et un marqueur bleu marine (sphère + flèche) sur la position courante du robot. Fond blanc, éclairage désactivé.

**Paramètres validés — scan 20/05_18h33 (2026-05-26) :**
```bash
# Avec marqueur robot
python3 tools/generate_video_build.py \
  Results_frames_magician/20/05_18h33/ \
  --orbit-start-deg 171 --orbit-deg 180 --elevation 20 \
  --zoom 0.28 --lookat-offset 0 -2 1 --frames-per-scan 5 \
  --output Results_frames_magician/20/05_18h33/build_video_marker.mp4

# Sans marqueur
python3 tools/generate_video_build.py \
  Results_frames_magician/20/05_18h33/ \
  --orbit-start-deg 171 --orbit-deg 180 --elevation 20 \
  --zoom 0.28 --lookat-offset 0 -2 1 --frames-per-scan 5 \
  --no-marker \
  --output Results_frames_magician/20/05_18h33/build_video_nomarker.mp4
```
**Notes :** angle départ = 360 × (t_voulu_s / durée_totale_s). Durée = N × frames_per_scan / fps (ex: 85 × 5 / 30 ≈ 14 s). Nécessite `scan_log.json` + images depth/RGB (pas un PLY seul).
Options : `--frames-per-scan` | `--fps` | `--elevation` | `--orbit-deg` | `--orbit-start-deg` | `--zoom` | `--lookat-offset DX DY DZ` | `--no-marker` | `--max-frames` | `--output`

**`tools/build_viewer.py`** — Viewer interactif frame-par-frame (Open3D GUI)

Charge un `scan_log.json`, reconstruit le nuage accumulé frame par frame, affiche la trajectoire bleu→rouge (sphères + flèches optiques comme `visualize_run`), et l'image RGB de la capture courante en bas à droite.

```bash
python3 tools/build_viewer.py \
  Results_frames_magician/20/05_18h33/
```

| Touche | Action |
|---|---|
| `ESPACE` / `→` | Frame suivante |
| `←` | Frame précédente |
| `-` / `Page↑` | Zoom avant |
| `=` / `Page↓` | Zoom arrière |
| `R` | Réinitialiser la vue |
| `T` | Afficher / masquer trajectoire |
| `Q` | Quitter |

Molette souris = zoom natif, drag = rotation / pan (persistants entre frames).

**Environnement :** Linux = `conda activate cloudspace` / Mac = `python3`.

---

## 11c. Visualisation des Imagined Gaussians (2026-05-20)

Les "imagined gaussians" sont les proxy points prédits par SconeOcc (probabilité d'occupation > 0.5) utilisés à chaque step du beam search pour planifier la trajectoire. Ce ne sont **pas** des gaussiennes 3DGS entraînées — ce sont des points 3D monde issus du champ d'occupation prédit.

### Ce qu'ils encodent

| Champ | Signification |
|---|---|
| Position XYZ | Où MAGICIAN imagine qu'il y a de la matière |
| Opacity [0.5–1.0] | Certitude : 1.0 = très solide, 0.5 = limite incertain |
| Novelty [0–1] | 0 = jamais observé depuis une caméra passée (= intéressant pour le planner), 1 = déjà vu |

### Export PLY depuis un run existant

Paramètre `imagined_gaussians_dir` ajouté à `compute_magician_trajectory_tiago()` (optionnel, `None` par défaut — sans impact sur `run_real.py`).

```bash
# Re-rejouer un run existant et exporter les imagined gaussians à chaque step
conda activate cloudspace && python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log Results_frames_magician/20/05_18h33/scan_log.json \
  --output_dir /tmp/rerun_test/ \
  --imagined_gaussians_dir Results_frames_magician/20/05_18h33/imagined_gaussians/ \
  --n_poses 50
# Sans --no_tsdf : surface_scene alimentée par TSDF → fidèle au run réel
# Avec --no_tsdf : plus rapide, surface_scene par voxel_deduplicate → résultat approché
```

Résultat : `step_0000.ply`, `step_0001.ply`, … `step_0050.ply` dans `imagined_gaussians/`.

### Encodage couleur dans le PLY

- **Rouge** (novelty=0, brightness∝opacity) : matière imaginée **jamais observée** — zone cible du planner
- **Bleu** (novelty=1, brightness∝opacity) : matière imaginée **déjà vue** depuis une pose précédente
- **Luminosité** : opacity — points brillants = très certains (occ~1), sombres = incertains (occ~0.5)
- Le champ float `opacity` est aussi stocké pour traitement externe (MeshLab / CloudCompare)

---

## 11b. Qualité reconstruction — résumé

**Commande optimale (validée 2026-06-02) :**
```bash
# Nuage
python3 tools/refusion_hires.py scan_log.json \
  --voxel 0.01 --depth-max 3.0 --mask-rows 0 128 --no-mesh --no-view
# Mesh
python3 tools/make_mesh_from_scan.py \
  scan_final_hires_v01cm_dmax30dm_norows0-128.ply \
  --depth 7 --density-quantile 0.35 --std-ratio 1.5 --no-view --output mesh.ply
```

**Artefact barre IR Orbbec Astra S — masque y=0–127 (révisé 2026-06-02) :**

| Zone | Lignes | Masque |
|---|---|---|
| Barre IR (toutes positions) | y = 0–127 | `--mask-rows 0 128` |

Masque unique couvrant l'intégralité de la zone haute. Décision prise après comparaison visuelle PLY (meilleur résultat vs double masque `50 128` + `0 15`).

- **Temps réel (MAGICIAN) :** `mask[:, 0:128, :, :] = False` avant resize dans `process_real_frame()`. ✅

**Profondeur max MAGICIAN — alignée sur qualité Astra S (2026-05-21) :**
`sensor_range` (default=70 u.=7m) **surchargé à 30 u.=3m** dans `test_tiago_room_config.json`.
`run_real.py` et `run_dry_run.py` lisent `test_config.get('sensor_range', params.sensor_range)`.

`sensor_range` affecte **uniquement** dans `_process_frame()` :
- `compute_partial_point_cloud` → pixels depth > 3m exclus du `part_pc` → `covered_scene`, `surface_scene`, `full_pc` ne voient plus de mesures bruitées lointaines
- `get_points_in_fov` → seuls les proxy points à < 3m de la caméra sont sélectionnés pour SconeOcc

`sensor_range` **n'affecte PAS** :
- **TSDF** (`TSDFFusion.integrate`) — pipeline indépendant, filtré par `--depth-max 3.0` en post-traitement
- **`png_depth_to_pt`** — le fichier `.pt` conserve tous les pixels valides jusqu'à `zfar=75m`
- **`get_signed_distance_to_depth_maps`** — la depth map complète est utilisée pour les distances signées des proxy points (déjà filtrés à < 3m) ; les pixels 3-7m présents dans la depth map sont inoffensifs dans ce contexte
- **Beam search + rendu gaussien** — utilisent `camera.zfar` (75m), pas `sensor_range`

→ Analyse complète artefacts : [docs/depth_bar_artifact.md](docs/depth_bar_artifact.md)

Filtre bilatéral → inutile (aucune différence visuelle mesurée).

→ Best practices reconstruction : [docs/reconstruction_quality.md](docs/reconstruction_quality.md)

---

## 11d. Pipeline P01 — Raffinement de pose via MASt3R (2026-05-29)

**Objectif :** corriger le drift AMCL résiduel (~3–7 cm/navigation) en remplaçant les poses RTAB-Map par des poses MASt3R alignées sur la frame `map`. Testé sur run 20/05_18h33 (86 frames).

**Contexte :** R01 confirmé — RTAB-Map publie `map→odom` avec loop closure. P01 est lancé quand même pour tester si MASt3R améliore la cohérence locale résiduelle.

**Choix MASt3R vs MapAnything (2026-05-27, conversation retrouvée) :** MapAnything (Meta + CMU, arXiv sept. 2025) est un transformer universel qui unifie DUSt3R, MASt3R, VGGT, etc. Il a été évalué pour le projet. Conclusion : MASt3R est le moteur SfM sous-jacent à MapAnything, plus simple et direct pour notre besoin (poses caméra depuis RGB). MapAnything aurait en plus du depth refinement, mais le TSDF 1cm + masque 0-128 est déjà propre → gain marginal non justifié. MapAnything est à reconsidérer seulement si R01 avait été négatif (drift RTAB-Map non corrigé).

### Scripts créés (tous dans `tools/`)

| Script | Étape | GPU requis | Entrée → Sortie |
|---|---|---|---|
| `p01_extract_frames.py` | 1 | Non | `scan_log.json` → `mast3r_frames/frame_XXXX.jpg` + `frame_mapping.json` |
| `p01_run_mast3r.py` | 2 | **Oui** | `mast3r_frames/` → `mast3r_poses.json` + `mast3r_depths/frame_XXXX_depth.png` |
| `p01_align_poses.py` | 3 | Non | `mast3r_poses.json` + `frame_mapping.json` → `override_poses.json` + `alignment_report.json` |
| `refusion_hires.py --override-poses` | 4a | Non | `scan_log.json` + `override_poses.json` → `scan_final_..._p01.ply` |
| `refusion_hires.py --mast3r-depth-dir` | 4b | Non | `scan_log.json` + `mast3r_depths/` → `scan_final_..._mast3rdepth.ply` (poses RTAB-Map, depth RGB-only) |

### État (2026-05-30)

- ✅ Étape 1 terminée : `Results_frames_magician/20/05_18h33/mast3r_frames/` — 86 frames + `frame_mapping.json`
- ✅ Étape 2 terminée : `mast3r_poses.json` généré — loss finale 0.033, 150 iter, Linux GPU tiago-Alienware-m15
- ✅ Étape 3 terminée : résidu moyen **45 cm** (médian 40 cm, max 158 cm) — TROP ÉLEVÉ (seuil < 5 cm)
- ❌ Étape 4 annulée : override poses inutilisables — RTAB-Map reste meilleur
- ✅ Étapes 3 & 4 : scripts prêts, testés (Umeyama résidu synthétique ~0.14 cm)

**Diagnostic échec P01 (2026-05-30) :** avec `--max_pairs 100` (≈ paires consécutives uniquement), MASt3R n'a pas de loop closure → drift en chaîne ouverte >> drift RTAB-Map corrigé. Pour que P01 soit utile, il faudrait plus de paires long-range (>200) ce qui dépasse la VRAM disponible sur RTX 2070. P01 serait à relancer sur une machine avec ≥ 16 Go VRAM avec `--max_pairs 500+`.

### Workflow complet

```bash
# ÉTAPE 1 — Mac (déjà fait pour 20/05_18h33)
python tools/p01_extract_frames.py Results_frames_magician/20/05_18h33/
# → Results_frames_magician/20/05_18h33/mast3r_frames/

# ÉTAPE 2 — Linux GPU (tiago-Alienware-m15, RTX 2070 8 Go VRAM)
conda activate cloudspace
# Installation MASt3R (pas de setup.py — PYTHONPATH via conda hook) :
#   git -C mast3r submodule update --init --recursive  (initialise dust3r + croco)
#   pip install -r mast3r/requirements.txt -r mast3r/dust3r/requirements.txt
#   pip install einops roma
#   Hook PYTHONPATH : /home/tiago/miniforge/envs/cloudspace/etc/conda/activate.d/mast3r_path.sh
mkdir -p checkpoints/
wget https://download.europe.naverlabs.com/ComputerVision/MASt3R/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
     -O checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth
# Commande validée RTX 2070 (--max_pairs 100 obligatoire, sinon OOM) :
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
python tools/p01_run_mast3r.py \
  Results_frames_magician/20/05_18h33/mast3r_frames/ \
  --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
  --max_pairs 100 --chunk_size 20
# Résultat : mast3r_poses.json + mast3r_run.log + mast3r_chunk_cache/
# IMPORTANT : --max_pairs 100 garantit que toutes les 86 images ont une pose
#   (paires consécutives i→i+1 en priorité absolue → connectivité assurée)

# ÉTAPE 3 — Mac (après récupération de mast3r_poses.json depuis Linux)
python tools/p01_align_poses.py Results_frames_magician/20/05_18h33/mast3r_frames/
# Vérifie : alignment_report.json → résidu moyen < 5 cm = bon

# ÉTAPE 4 — Mac
python3 tools/refusion_hires.py \
  Results_frames_magician/20/05_18h33/scan_log.json \
  --override-poses Results_frames_magician/20/05_18h33/mast3r_frames/override_poses.json \
  --voxel 0.01 --depth-max 3.0 --mask-rows 0 128 --no-mesh --no-view
# → scan_final_hires_v01cm_dmax30dm_norows0-128_p01.ply
```

### Détails techniques

**Umeyama Sim3** : algorithme d'alignement qui trouve (s, R, t) tel que `s * R @ t_mast3r[i] + t ≈ t_rtabmap[i]` pour tous les centres caméra. Scale libre car MASt3R n'a pas d'unité métrique absolue. Code dans `p01_align_poses.py:umeyama()`.

**`--override-poses`** dans `refusion_hires.py` : override keyed by `depth_path`. Si une frame n'a pas de pose override (frame filtrée par tilt, frame absente de MASt3R), fallback automatique sur la pose RTAB-Map originale.

**`--mast3r-depth-dir`** dans `refusion_hires.py` : remplace les depth maps Astra par les depth maps MASt3R (RGB-only, sans artefact IR barre). Fichiers nommés `frame_XXXX_depth.png`, uint16 mm, 640×480 (resizés depuis 512×384 avec INTER_NEAREST). Échelle ancrée via `alignment_report.json:sim3_scale` (Umeyama), fallback hauteur caméra (1.1929 m). Suffixe PLY : `_mast3rdepth`.

**PLY de sortie** : suffixe `_p01` (poses MASt3R) ou `_mast3rdepth` (depth MASt3R + poses RTAB-Map). Comparer les deux avec le PLY RTAB-Map brut pour évaluer le gain.

**Étape 4b — commande (Linux GPU ou Mac) :**
```bash
# Régénérer les depth maps MASt3R 640×480 (chunks en cache → ~35 s) :
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
python tools/p01_run_mast3r.py Results_frames_magician/20/05_18h33/mast3r_frames/ \
  --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
  --max_pairs 100 --chunk_size 20
# → mast3r_frames/mast3r_depths/frame_XXXX_depth.png (86 fichiers, uint16 mm, 640×480)

# Refusion avec depth MASt3R + poses RTAB-Map (pas de --mask-rows, pas d'artefact IR) :
python tools/refusion_hires.py \
  Results_frames_magician/20/05_18h33/scan_log.json \
  --mast3r-depth-dir Results_frames_magician/20/05_18h33/mast3r_frames/mast3r_depths/ \
  --voxel 0.01 --depth-max 3.0 --no-mesh --no-view
# → scan_final_hires_v01cm_dmax30dm_mast3rdepth.ply
```

---

## 11e. Pistes RGB-only point cloud — post-P01

**Contexte (2026-05-30) :** P01 archivé. Deux raisons d'explorer des alternatives RGB-only :
1. Astra a un artefact barre IR (masqué par `--mask-rows 50 128 --mask-rows-2 0 15`, mais des lignes depth sont perdues)
2. MASt3R produit des depth maps prédites — testées, résultats mauvais (voir ci-dessous)

---

### Synthèse conceptuelle — les 3 façons de produire des points 3D (2026-06-03)

Il existe trois mécanismes fondamentalement différents pour obtenir des points 3D depuis les données du run :

| Mécanisme | Comment ça marche | Entrée | Précision | Limitations |
|---|---|---|---|---|
| **Mesure physique (Astra)** | Temps de vol infrarouge : laser IR → rebond → distance calculée | Lumière IR | 1-2 mm | Artefact barre IR, ~48% pixels invalides (zones sans retour IR), portée ~3m |
| **Triangulation multi-vues (MASt3R SfM)** | Deux images RGB d'angles différents → correspondances → triangulation géométrique (comme deux yeux) | Paires d'images RGB | ~1-5 cm | Besoin de loop closure pour éviter le drift en chaîne ; scale non métrique |
| **Prédiction monoculaire (map-anything depth_z, Marigold…)** | Réseau neuronal qui devine la profondeur depuis une seule image | 1 image RGB | ~5-10 cm (bruyant) | Scale arbitraire par frame, zéro pixel invalide → bruit partout, monoculaire ≠ triangulation |

**La règle clé :** triangulation (MASt3R, stéréo) >> mesure physique (Astra) >> prédiction monoculaire.  
map-anything `pts3d_cam` en mode RGB-only est en réalité une **prédiction monoculaire** (un seul œil), pas de la triangulation — c'est pour ça que son scale est arbitraire par frame.

---

### Ce que fait exactement MASt3R Run 3 (pipeline `p01_dense_ply.py`)

**Entrée :** uniquement les JPEGs RGB extraits par `p01_extract_frames.py` → `mast3r_frames/frame_XXXX.jpg`

**Zéro depth Astra. Zéro poses RTAB-Map.**

Étapes internes :
1. `p01_run_mast3r.py` — MASt3R analyse 100 paires d'images RGB → pour chaque paire, trouve les correspondances de pixels et triangule → produit des `pts3d` locaux + poses internes
2. `scene.compute_global_alignment()` — aligne toutes les paires dans un repère 3D commun (global bundle adjustment)
3. `scene.get_pts3d()` — extrait les points 3D dans ce repère global (en unités MASt3R, non métriques)
4. Scale estimé par Umeyama en comparant avec les centres caméra RTAB-Map

**Pourquoi Run 3 > Run 1 (chrono sans loop closure) :** MASt3R en chaîne ouverte accumule un drift angulaire → la frame 0 et la frame 85 ne se rejoignent pas → pièce dupliquée. Les 15 paires de loop closure spatiales (dist <0.5m, angle <45°) referment la boucle → le bundle adjustment corrige le drift → la pièce reste cohérente.

**Pourquoi Run 2 (réordonnement NN) était mauvais :** réordonner les frames par proximité XY ne garantit pas l'overlap visuel — deux positions proches peuvent regarder dans des directions opposées. L'ordre chronologique est naturellement bon (le robot avance, chaque frame voit ~80% de la précédente).

---

### Conclusion générale — 2026-05-30 ✅

**Le bottleneck n'est pas le capteur depth, c'est les poses RTAB-Map.**

| Approche | Mécanisme depth | Poses | Résultat |
|---|---|---|---|
| **Astra + double masque** | Mesure physique 1-2mm | RTAB-Map ~3-7 cm drift | **Meilleur disponible (TSDF)** |
| MASt3R `get_pts3d()` Run 1 chron | Triangulation ~1-5 cm | MASt3R (chaîne ouverte) | Beau mais ghost room |
| MASt3R `get_pts3d()` Run 2 reordered | Triangulation ~1-5 cm | MASt3R (loop closure partiel) | ❌ Décalé, inutilisable |
| **MASt3R `get_pts3d()` Run 3** (chron + loop closure spatial) | Triangulation ~1-5 cm | MASt3R (loop closure ✓) | ✅ **Meilleur RGB-only** |
| Hybride MASt3R pts3d + poses RTAB-Map | Triangulation ~1-5 cm | RTAB-Map ~3-7 cm drift | ≈ Astra + mask (pas mieux) |
| map-anything `depth_z` P02 | Prédiction monoculaire ~5-10 cm | RTAB-Map | ❌ Bruyant, inutilisable |
| map-anything `pts3d_cam` RGB-only (1 frame) | Prédiction monoculaire dense | non métrique | Propre sur 1 frame, ⏳ non testé scène entière |
| map-anything depth completion (RGB + Astra) | Prédiction monoculaire guidée | non métrique | Propre mais très sparse (~33k pts/frame) |

**Pourquoi MASt3R `get_pts3d()` est si propre :** triangulation multi-vues = plusieurs images contraignent chaque point géométriquement. Fondamentalement différent de map-anything qui prédit depuis un seul œil.

**Résultat clé :** MASt3R Run 3 (loop closure spatial automatique) dépasse visuellement l'Astra + mask — pièce propre, surfaces lisses, zéro artefact IR — avec uniquement les 86 images RGB. 15 paires bien choisies suffisent sur RTX 2070 8 GB.

**Pour aller encore plus loin :**
- MASt3R avec ≥ 500 paires → ≥ 16 GB VRAM (RTX 2070 insuffisant)
- Améliorer les poses RTAB-Map (meilleure calibration, plus d'inliers, FK amélioré)

### Observations map-anything par frame — p02_quick_compare (2026-06-03, snapshot 193047)

**`ma_depthcompl` (depth completion = RGB + Astra)** : propre mais très sparse (~33k pts/frame vs ~100k+ Astra filtré). Moins de pixels que l'Astra + masque 50-128 + 0-15. La depth Astra sert de guide mais ne densifie pas — map-anything conserve sa confiance native, qui est basse sans triangulation.

**`ma_rgbonly` (RGB-only, sans depth Astra)** : très complet (~180k pts/frame), murs très nets, voit plus loin que l'Astra (Astra limité à ~3m valides, map-anything voit jusqu'à ~8m). Géométrie propre sur une frame. Scale non métrique (arbitraire par frame sans pose ni is_metric_scale).

**→ Piste P03 non testée : `pts3d_cam` RGB-only + scale ancré sur Astra + poses RTAB-Map**
- Prendre `pts3d_cam` map-anything RGB-only pour chaque frame (propre, dense, > 3m)
- Estimer le scale par frame via les pixels Astra valides hors zone IR (régression médiane)
- Appliquer la pose RTAB-Map cam2world → coords monde
- Fusionner les 86 frames → nuage scène
- Avantage : combinerait la richesse géométrique map-anything + scale Astra + loop closure RTAB-Map

**Pourquoi l'hybride MASt3R + RTAB-Map ne résout pas le problème :** même avec des pts3d MASt3R précis en coords caméra, les reprojeter dans le monde via poses RTAB-Map hérite du drift RTAB-Map (~3-7 cm). Le résultat serait similaire à l'Astra + mask, sans amélioration nette.

**La vraie solution pour dépasser l'Astra + mask :**
- MASt3R avec loop closure → nécessite ≥ 500 paires → ≥ 16 GB VRAM (RTX 2070 insuffisant)
- Améliorer les poses RTAB-Map (meilleure calibration, plus d'inliers, FK amélioré)

**→ Meilleur résultat disponible : Astra + masque 0-128** (`scan_final_hires_v01cm_dmax30dm_norows0-128_q035_mesh.ply` sur Mac)

### Résultats MASt3R depth maps (étape 4b) — ❌ ÉCHEC (2026-05-30)

**Approche :** utiliser `scene.get_depthmaps()` de MASt3R, ancrer l'échelle via hauteur caméra (1.1929 m), refusion TSDF avec `--mast3r-depth-dir`.

**Deux problèmes fondamentaux :**

| Problème | Observation | Impact |
|---|---|---|
| **Scale incohérent par frame** | Astra médian vs MASt3R médian : ratio 0.96x (frame 10), 1.5x (frame 78), 1.6x (frame 80) | Un scalaire global ne suffit pas — les frames ont chacune leur scale interne |
| **0% pixels invalides** | Astra : ~48% pixels à 0 (zones sans retour IR) ; MASt3R : 0% zeros (prédit pour chaque pixel) | TSDF reçoit du bruit sur toutes les zones où l'Astra aurait ignoré les pixels |

**Résultat :** `scan_final_hires_v01cm_dmax30dm_mast3rdepth.ply` (100 MB, 2M points) — qualité similaire à Astra sans masque. À ignorer.

**Référence de qualité actuelle :** Astra + masque 0-128 — mesh `scan_final_hires_v01cm_dmax30dm_norows0-128_q035_mesh.ply`

### Pistes à explorer (priorité décroissante)

| Piste | Idée | Complexité | Requis |
|---|---|---|---|
| **MASt3R `get_pts3d()` dense** | **Run 3 loop closure spatial ✅ MEILLEUR RGB-ONLY** — pièce propre, détails, quasi sans décalage. Run 1 chron: beau / ghost room. Run 2: ❌ | Faible | Linux GPU |
| **map-anything monoculaire** | ❌ TESTÉ (2026-05-30) — bruyant (~5-10 cm/pixel), murs non plats. Monoculaire ≠ triangulation | Moyen | Conda env mapanything |
| **Hybride MASt3R pts3d + poses RTAB-Map** | ❌ Pas implémenté, mais théoriquement inutile : drift RTAB-Map (~3-7 cm) reste le bottleneck | — | — |
| **Monocular depth (Marigold/DepthPro)** | ❌ Même problème que map-anything — monoculaire = bruyant | — | — |

### Run 1 — ordre chronologique (2026-05-30) ✅ géométrie / ❌ pièce dupliquée

```bash
python tools/p01_dense_ply.py Results_frames_magician/20/05_18h33/mast3r_frames/ ...
# → mast3r_frames/mast3r_dense_v01cm_conf1p5.ply (5.16M points)
# Bounds Z [-10.14, 6.47] (range 16.6m — pièce dupliquée)
```
Géométrie magnifique, zéro artefact IR. Mais pièce fantôme = deux copies superposées.
Cause : chaîne ouverte sans loop closure (paires consécutives uniquement, frame 0 ≠ frame 85 dans le graphe).

### Run 2 — réordonnement NN + loop pair (0,85) forcé (2026-05-30) ❌ Mauvais

**Méthode :**
- `tools/p01_reorder_frames.py` → NN TSP start=12, loop spatial 0.91m (vs 2.83m chron)
- `tools/p01_run_mast3r.py` → paire (0,85) forcée en premier dans les 100 paires
- Score MASt3R paire (0,85) = **51.62** ✓ (overlap significatif détecté)

```bash
python tools/p01_dense_ply.py Results_frames_magician/20/05_18h33/mast3r_frames_reordered/ ...
# → mast3r_frames_reordered/mast3r_dense_v01cm_conf1p5.ply (2.94M points)
# Bounds Z [-3.46, 3.23] (range 6.7m — vs 16.6m chron → forte réduction)
# scale_m_per_unit = 1.8562 m/unit, loss finale 0.0223
```
**Signaux positifs :** bounds Z 2.5× plus compactes, 2.94M pts vs 5.16M (moins de duplication). À confirmer visuellement.

**Workflow complet pour re-générer :**
```bash
# Étape 1 — réordonnement (n'importe quelle machine)
python tools/p01_reorder_frames.py \
  Results_frames_magician/20/05_18h33/mast3r_frames/ \
  Results_frames_magician/20/05_18h33/scan_log.json
# Étape 2 — inférence Linux GPU (~2 min, chunks déjà en cache)
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
python tools/p01_run_mast3r.py mast3r_frames_reordered/ \
  --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
  --max_pairs 100 --chunk_size 20
# Étape 3 — dense PLY Linux GPU (~1-2 min)
python tools/p01_dense_ply.py mast3r_frames_reordered/ \
  --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
  --conf-thr 1.5 --voxel 0.01
```

### Run 3 — paires loop closure spatiales (position + angle) (2026-05-30) ✅ MEILLEUR RÉSULTAT

**Résultat visuel :** pièce à la bonne échelle, surfaces presque sans décalage, beaucoup de détails, zéro artefact IR barre. Qualité nettement supérieure à l'Astra + masque sur le plan visuel.

**Fichiers :**
- `mast3r_frames/mast3r_dense_v01cm_conf1p5.ply` — Run 3 (103 MB, garder local / clé USB)
- `mast3r_frames/mast3r_dense_v01cm_conf1p5_run1_chron.ply` — Run 1 pour comparaison

**Visualiser :**
```bash
conda activate cloudspace
python -c "
import open3d as o3d
pcd = o3d.io.read_point_cloud('Results_frames_magician/20/05_18h33/mast3r_frames/mast3r_dense_v01cm_conf1p5.ply')
o3d.visualization.draw_geometries([pcd])
"
```

**Métriques :**
- 3.99M points (voxel 1 cm), loss finale 0.0293
- Bounds Z [-5.76, 4.95] (range 10.7m — ghost room très réduit vs 16.6m Run 1)
- 15 paires loop closure actives, scores 59–64 (overlap visuel confirmé)

**Ce qui est entré dans ce résultat :**
- **Entrée :** uniquement 86 images RGB (`mast3r_frames/frame_0000.jpg` → `frame_0085.jpg`)
- **Aucune depth Astra, aucune pose RTAB-Map, aucune intrinsèque explicite**
- **Modèle :** MASt3R `AsymmetricMASt3R ViT-Large BaseDecoder 512` (checkpoint local)

**Ce que MASt3R fait :**
1. **Inférence pairwise** — pour chaque paire (i,j), triangulation stéréo : compare les deux images comme deux yeux → prédit pts3d locaux
2. **Alignement global** (`PointCloudOptimizer`, 150 iter) — optimise toutes les poses simultanément pour satisfaire toutes les contraintes → cohérence globale

**Pourquoi Run 3 > Run 1 (chrono sans loop closure) :** Run 1 = chaîne ouverte, drift en bout → ghost room. Run 3 = 15 paires "ponts" sélectionnées sur **position robot ET direction caméra** (dist <0.5m, angle <45°, gap >20 frames) ferment la boucle → l'optimiseur contraint les deux extrémités → une seule pièce.

**Paires loop closure sélectionnées (top candidats) :**
- `(24,59)` : 0.01m, angle 1° — même position, même direction exacte
- `(25,61)`, `(26,61)`, `(30,62)` : <0.05m, angle 30°
- `(21,55)` : 0.07m, angle 44°
- 24 candidats valides au total, 15 retenus distribués sur la trajectoire

**Workflow complet pour régénérer sur un autre run :**
```bash
# Étape 1 — extraction frames (n'importe quelle machine)
python tools/p01_extract_frames.py <scan_dir>/scan_log.json

# Étape 2 — inférence MASt3R (Linux GPU, ~2 min)
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
conda run -n cloudspace python tools/p01_run_mast3r.py \
  <scan_dir>/mast3r_frames/ \
  --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
  --max_pairs 100 --chunk_size 20
# → sélection automatique 85 consécutives + 15 loop closure spatiales

# Étape 3 — nuage dense (Linux GPU, ~2 min)
conda run -n cloudspace python tools/p01_dense_ply.py \
  <scan_dir>/mast3r_frames/ \
  --checkpoint checkpoints/MASt3R_ViTLarge_BaseDecoder_512_catmlpdpt_metric.pth \
  --conf-thr 1.5 --voxel 0.01 --tag run3_lc
# → mast3r_dense_v01cm_conf1p5_run3_lc.ply
```

---

**Pipeline P02 — map-anything + poses RTAB-Map (EN COURS 2026-05-30)**

**Stratégie :** map-anything reçoit RGB + intrinsèques Astra + pose RTAB-Map cam2world → prédit depth métrique sans artefact IR → refusion_hires.py avec ces depths + poses RTAB-Map (pas de mask, pas de scale global à estimer).

**Avantages vs MASt3R seul :**
- Scale métrique direct par frame (poses RTAB-Map = référence absolue)
- Loop closure via RTAB-Map (pas via MASt3R)
- Pas d'artefact IR (RGB-only)

**Convention poses :** map-anything attend OpenCV cam2world (+X droit, +Y bas, +Z avant). RTAB-Map donne ROS world→camera (z haut, x devant). Conversion nécessaire dans le script.

**Installation Linux GPU (2026-05-30) ✅ :**
```bash
# Env mapanything (Python 3.11) : /home/tiago/miniforge/envs/mapanything/
# PyTorch 2.4.0+cu121, map-anything installé
# Modèle DINOv2 ViT-G/14 : /home/tiago/.cache/torch/hub/ (4.23 GB, déjà téléchargé)
# Poids map-anything : /home/tiago/.cache/huggingface/ (téléchargé automatiquement)
# VRAM modèle : 4.9 GB float32 + autocast bf16 pour les activations
# 1 frame à la fois (OOM si batch > 1 sur RTX 2070 8GB)
```

**Commande d'inférence (Linux GPU) :**
```bash
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
/home/tiago/miniforge/envs/mapanything/bin/python tools/p02_mapanything_depth.py \
  Results_frames_magician/20/05_18h33/scan_log.json
# → mapanything_depths/snapshot_XXXXXX_depth_depth.png (86 fichiers)
# ~30s/frame × 86 = ~40 min
```

**Validation 2 frames (2026-05-30) :**
- Frame 0 : Astra median=4647mm, map-anything=5079mm (+9%) ✓
- Frame 1 : Astra median=5205mm, map-anything=5537mm (+6%) ✓
- Scale ancré correctement par poses RTAB-Map

**Après inférence → fusion (conda activate cloudspace) :**
```bash
python tools/refusion_hires.py \
  Results_frames_magician/20/05_18h33/scan_log.json \
  --mast3r-depth-dir Results_frames_magician/20/05_18h33/mapanything_depths/ \
  --voxel 0.01 --depth-max 3.0 --no-mesh --no-view
# → scan_final_hires_v01cm_dmax30dm_mast3rdepth.ply
# Pas de --mask-rows : pas d'artefact IR dans ces depths
```

**Script à créer :** `tools/p02_mapanything_depth.py`
- Entrée : `scan_log.json` (contient poses RTAB-Map + chemins images)
- Sortie : `mapanything_depths/frame_XXXX_depth.png` (uint16 mm, 640×480)
- Puis : `refusion_hires.py --mast3r-depth-dir mapanything_depths/ --no-mask` (pas de mask, pas d'artefact)

**Clé API model.infer :**
```python
views = [{"img": rgb, "intrinsics": K_3x3, "camera_poses": T_cam2world_opencv, "is_metric_scale": torch.tensor([True])} for ...]
predictions = model.infer(views, memory_efficient_inference=True, use_amp=True, amp_dtype="bf16")
depth_z = predictions[i]["depth_z"]  # (H, W) metres
```

---

## 11f. Pipeline P02 — Depth completion via MapAnything

**Objectif :** améliorer la qualité de ce que voit MAGICIAN en remplaçant les depth maps Astra S (bruitées, ~30% invalides, zone IR maskée 0:127) par des depth maps complètes produites par MapAnything.

**Contexte (2026-06-02) :** comparaison visuelle PLY a confirmé que `gathering_factor=10%` est suffisant pour MAGICIAN. La question ouverte : est-ce que MapAnything améliore *la qualité* des points (couvre la zone maskée, comble les pixels invalides) de façon utile pour SconeOcc ?

### Étapes du pipeline

| Étape | Script | GPU | Entrée → Sortie |
|---|---|---|---|
| **Comparaison rapide** | `p02_quick_compare.py` | Oui | RGB + depth → 2 PLY MapAnything |
| **P02 complet** (si résultats OK) | À créer | Oui | scan_log.json → depth maps complétées |
| **Re-fusion** (si résultats OK) | `refusion_hires.py --mapanything-dir` | Non | depth maps → PLY final |

### État (2026-06-02)

- ⏳ Comparaison rapide à lancer sur Linux GPU

### Commande comparaison rapide (Linux GPU)

```bash
# Prérequis (une seule fois)
git clone https://github.com/facebookresearch/map-anything.git
cd map-anything && pip install -e .
cd ..  # revenir à la racine MAGICIAN_last

# Lancer sur la frame de référence
python tools/p02_quick_compare.py \
  captured_data/snapshot_20260520_193047_rgb.jpg \
  --out_dir ~/Desktop/ply_compare/
# Génère :
#   snapshot_20260520_193047_ma_rgbonly.ply      ← MapAnything RGB-only
#   snapshot_20260520_193047_ma_depthcompl.ply   ← MapAnything RGB + depth Astra
# Comparer avec les 3 PLY Astra déjà sur le bureau (raw, filt_3m_ir, magician)
```

### API MapAnything (résumé)

```python
from mapanything.models import MapAnything
from mapanything.utils.image import preprocess_inputs

model = MapAnything.from_pretrained("facebook/map-anything").to(device)

# Mode depth completion : RGB + depth Astra + intrinsics
views = [{"img": img_tensor,          # (H,W,3) float [0,255]
          "intrinsics": K_tensor,      # (3,3)
          "depth_z": depth_m_tensor,   # (H,W) float mètres, 0 = invalide
          "is_metric_scale": torch.tensor([True])}]

preds = model.infer(preprocess_inputs(views), ...)
pts3d_cam = preds[0]["pts3d_cam"]  # (B,H,W,3) coords caméra
conf      = preds[0]["conf"]       # (B,H,W) score confiance
```

**Seuil confiance recommandé :** `conf >= 1.5` (valeur par défaut `p02_quick_compare.py`). À ajuster selon résultats visuels.

---

## 11g. Pipeline P03 — map-anything `pts3d_cam` RGB-only + scale Astra + poses RTAB-Map (2026-06-03)

**Motivation :** `p02_quick_compare` a révélé que `pts3d_cam` en mode RGB-only donne ~180k points/frame, murs très nets, portée > 3m — bien plus dense que `depth_z` (P02) ou l'Astra masquée. Contrairement à P02 qui utilisait les depth maps prédites (mauvaises), P03 utilise les `pts3d_cam` directement comme nuage caméra, avec scale ancré sur les pixels Astra valides.

**Différence clé vs P02 :** P02 = depth maps 2D → TSDF. P03 = pts3d 3D en espace caméra → projection monde directe par multiplication de matrice.

### Stratégie

Pour chaque frame :
1. `map-anything` RGB-only + intrinsèques Astra → `pts3d_cam` (H_out×W_out×3, scale arbitraire)
2. **Scale estimation par frame** : `scale = median(Z_astra[valide] / Z_ma_resized[valide])` — pixels Astra hors barre IR, `<=3m`
3. `pts3d_cam * scale` → coords caméra métriques
4. `T_cam2world @ pts3d_cam_metric` → coords monde
5. Filtre : `conf >= p10`, `Z_metric in (0, depth_max]`
6. Concaténation naïve de toutes les frames (pas de TSDF)

**Script :** `tools/p03_mapanything_scene.py`

```bash
# Run complet 86 frames avec cache (une seule fois ~40 min)
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
/home/tiago/miniforge/envs/mapanything/bin/python tools/p03_mapanything_scene.py \
    Results_frames_magician/20/05_18h33/scan_log.json \
    --scale-mode per-frame --depth-max 6.0 \
    --save-cache Results_frames_magician/20/05_18h33/p03_cache/ \
    --export-depths Results_frames_magician/20/05_18h33/p03_depths/ \
    --out Results_frames_magician/20/05_18h33/p03_perframe_dmax6.ply

# Re-exporter depths / re-générer PLY depuis le cache (~secondes, sans GPU)
/home/tiago/miniforge/envs/mapanything/bin/python tools/p03_mapanything_scene.py \
    Results_frames_magician/20/05_18h33/scan_log.json \
    --load-cache Results_frames_magician/20/05_18h33/p03_cache/ \
    --export-depths Results_frames_magician/20/05_18h33/p03_depths/ \
    --out Results_frames_magician/20/05_18h33/p03_perframe_dmax6.ply

# TSDF depuis les depth maps exportées
conda activate cloudspace && \
python tools/refusion_hires.py \
    Results_frames_magician/20/05_18h33/scan_log.json \
    --mast3r-depth-dir Results_frames_magician/20/05_18h33/p03_depths/ \
    --voxel 0.01 --depth-max 6.0 --no-mesh --no-view && \
mv Results_frames_magician/20/05_18h33/scan_final_hires_v01cm_dmax60dm_mast3rdepth.ply \
   Results_frames_magician/20/05_18h33/p03_86frames_tsdf_dmax6.ply

# Options : --stride N | --max-frames N | --depth-max M | --conf-percentile N
#           --scale-mode per-frame|global|both
#           --save-cache <dir> | --load-cache <dir>
#           --export-depths <dir>
```

### Observations (2026-06-03)

**86 frames stride=1, depth-max=6m, scale per-frame :**
- PLY brut : 14.7M points, beaucoup de détails, peu bruité ✅ **Scène entière visible** (toute la salle, portée 6m vs seulement côté gauche avec Astra 3m)
- Quelques décalages inter-frames (~cm) dus au drift RTAB-Map — géométrie par frame propre
- TSDF v1 (scale global + pas de masque conf) : 333 MB, **plus bruité que le brut** ❌
- TSDF v2 (scale per-frame + masque conf, fix appliqué) : **toujours plus bruité que le brut** ❌ — **conclusion définitive : TSDF inutile pour map-anything**

### Leçons apprises

| Leçon | Détail |
|---|---|
| Scale per-frame > scale global | Le scale varie réellement entre frames (pas que du bruit) |
| **TSDF inutile pour map-anything** | TSDF v1 et v2 sont tous les deux plus bruités que le brut — conclusion définitive |
| Pourquoi TSDF échoue ici | TSDF conçu pour des mesures calibrées et cohérentes. map-anything produit des biais systématiques → TSDF les moyenne et floute les surfaces au lieu de les nettoyer |
| Pourquoi brut fonctionne mieux | Zones haute-confiance = beaucoup de points convergents (nets visuellement). Zones floues = naturellement peu de points. Pas de moyennage destructeur |
| Cache essentiel | ~40 min d'inférence → sauvegarder pts3d_cam+conf+scale par frame en .npz |

**→ Meilleur résultat P03 : concaténation brute per-frame, 86 frames, depth-max=6m**
Fichier : `p03_perframe_dmax6_perframe.ply` (212 MB, 14.7M pts)

### PLY générés dans Results_frames_magician/20/05_18h33/ — état 2026-06-03

| Fichier | Taille | Source depth | Fusion | Frames | Portée | À garder ? |
|---|---|---|---|---|---|---|
| **`p03_perframe_dmax6_perframe.ply`** | 212 MB | map-anything RGB-only (pts3d_cam) | Concaténation brute | 86 | 6m | ✅ Référence P03 brut |
| **`p03_86frames_tsdf_dmax6.ply`** | 333 MB | map-anything RGB-only (depth maps exportées) | TSDF voxel 1cm | 86 | 6m | ❌ Plus bruité que le brut |
| `scan_final_hires_v01cm_dmax60dm_mapanythingdepth.ply` | 333 MB | map-anything `depth_z` (P02, mauvais scale) | TSDF voxel 1cm | 86 | 6m | ❓ Origine inconnue (autre session ?) |
| `scan_final_hires_v01cm_dmax30dm_mast3rdepth.ply` | 103 MB | MASt3R depth maps (scale incohérent) | TSDF voxel 1cm | 86 | 3m | ❌ Résultat mauvais (P01 étape 4b) |
| `scan_final_hires_v01cm_dmax30dm_mast3rdepth_OLD_mast3r.ply` | 100 MB | MASt3R depth maps (ancienne version) | TSDF voxel 1cm | 86 | 3m | ❌ À ignorer |
| `scan_final_hires_v01cm_dmax30dm_norows50-128_norows0-15_q035_mesh.ply` | 1.4 MB | **Astra + double masque IR** | TSDF + mesh Poisson | 86 | 3m | ✅ **Référence Astra (meilleur connu)** — sur Mac |
| `scan_final_hires_v02cm_dmax30dm.ply` | 20 MB | Astra (sans masque raffiné) | TSDF voxel 2cm | 86 | 3m | ❌ Ancien, remplacé |

### P04 — Dry run MAGICIAN avec depths P03 (⏳ À lancer sur Linux)

**Objectif :** vérifier si MAGICIAN planifie mieux avec les depth maps P03 (map-anything, 6m) vs Astra (3m).

**Ce que le dry run mesure :**
- `coverage_evolution` — est-ce que la couverture monte plus vite avec P03 ?
- `imagined_gaussians/` — les proxy points sont-ils plus denses / étendus ?
- Validation pipeline : le format P03 est-il compatible sans crash ?

**Ce qu'il ne mesure pas :** la trajectoire réelle (les frames sont rejouées dans l'ordre fixe du scan, le beam search ne détermine pas quelle frame est capturée).

**Prérequis :** lancer sur Linux (tiago-Alienware-m15). `setup_test` charge les scènes d'entraînement MAGICIAN (`data/bridge`, etc.) qui n'existent pas sur Mac.

**Modification apportée à `run_dry_run.py` :** flag `--depth_override_dir` ajouté. Remplace `depth_path` de chaque frame par `{stem_original_depth}_depth.png` dans le répertoire fourni (convention compatible avec `p03_mapanything_scene.py --export-depths`).

```bash
# Sur tiago-Alienware-m15
cd ~/MAGICIAN_last && conda activate cloudspace

# Test rapide 10 poses
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log Results_frames_magician/20/05_18h33/scan_log.json \
  --depth_override_dir Results_frames_magician/20/05_18h33/mapanything_depths/ \
  --output_dir output_dry_run_p03/ \
  --sensor_range 60 \
  --no_tsdf \
  --n_poses 10

# Run complet (sans --n_poses) si le test rapide passe
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log Results_frames_magician/20/05_18h33/scan_log.json \
  --depth_override_dir Results_frames_magician/20/05_18h33/mapanything_depths/ \
  --output_dir output_dry_run_p03_full/ \
  --sensor_range 60 \
  --no_tsdf \
  --imagined_gaussians_dir output_dry_run_p03_full/imagined_gaussians/

# Baseline Astra pour comparer (même scan, sans override)
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log Results_frames_magician/20/05_18h33/scan_log.json \
  --output_dir output_dry_run_astra/ \
  --no_tsdf

# Comparer : coverage_evolution dans les deux dry_run_summary.json
```

**Vérifier que `mapanything_depths/` est bien présent sur Linux avant de lancer** (86 fichiers `snapshot_*_depth_depth.png`).

---

## 11h. Structure de sortie run_real.py (2026-06-03)

**Output dir auto-généré** : `Results_frames_magician/DD/MM_HHhMM/` (horodatage au lancement).

**Fichiers sauvegardés à chaque step, même si crash :**

| Fichier | Contenu | Fréquence d'écriture |
|---|---|---|
| `frame_XXXX.pt` | RGB-D + pose MAGICIAN (PyTorch dict) | Après chaque capture |
| `scan_log.json` | Poses RTAB-Map + chemins images | Après chaque capture |
| `real_run_summary.json` | Stats, coverage, skipped_poses, failed_base_keys | Après chaque `pose_i++` |
| `decisions_log.json` | Décision beam search par step (pose choisie, score, n_gaussians, nav_result) | Après chaque navigation |
| `imagined_gaussians/step_XXXX.ply` | Proxy points avec occ>0.5, colorés rouge/bleu par novelty | Avant chaque navigation |
| `tsdf_snapshots/tsdf_step_XXXX.ply` | PLY TSDF courant (si `--save_tsdf_every N`) | Tous les N steps |

**`decisions_log.json` — champs clés par step :** `step`, `n_gaussians`, `n_unseen`, `chosen_pose_ros` (x_m, y_m, theta_deg, tilt_deg), `chosen_score`, `t_beam_s`, `nav_result` ("success"/"failed"/"skipped_interactive").

**`imagined_gaussians/step_XXXX.ply` — encodage couleur :** rouge = jamais vu (novelty<0.5, cible du planner), bleu = déjà vu (novelty=1), luminosité ∝ opacity (certitude d'occupation).

→ Format complet de chaque fichier : [docs/run_real_output_structure.md](docs/run_real_output_structure.md)

---

## 12. Modules TIAGo disponibles non exploités (pistes futures)

| Module | Piste | Priorité |
|---|---|---|
| `/joint_states` | Pose caméra déterministe : `map→base` (AMCL ~2 cm) + `/joint_states` (encodeurs exacts) + URDF | Haute |
| RTAB-Map loop closure | Brancher `T_map_base` sur RTAB-Map au lieu d'AMCL → corrige drift cumulatif sur runs longs. **Critique.** | **Haute** |
| Calibration offset axe-tilt/caméra | Vérifier FK tilt sur position fixe sans navigation (voir section 8 — réévalué 2026-05-21) | Moyenne |
| Laser complet | Comparer `/scan_raw` avec plan connu → valider pose | Moyenne |
| `/rtabmap/info` | Conditionner capture à nb inliers suffisant (seuil ~30) | Moyenne |
| `/base_imu/data` | Détecter si robot stabilisé avant capture | Basse |

---

## 13. Configuration scène réelle

**Fichiers générés par `room_settings_generator.py` (2026-05-12) :**
- `data/scenes/tiago_room/settings.json` — bornes pièce 4×2.5×6 m, `visibility_ratio=1.0`
- `data/scenes/tiago_room/occupied_pose.pt` — 70 poses, toutes libres
- `configs/test/test_tiago_room_config.json`

**Convention settings.json :**
- `x_min/x_max` en mètres physiques (× 10 à la lecture par MAGICIAN)
- MAGICIAN X_mag = axe largeur (= ROS y si ZX), Z_mag = axe longueur (= ROS x si ZX)
- `visibility_ratio = 1.0` (pas de mesh GT en déploiement réel)

---

## 14. Commandes REPL main.py

| Commande | Description |
|---|---|
| `m2_demo` | Affiche la table de conversion Maillon 2 |
| `m2_goto X Y Z elev azim` | Exécute un goal MAGICIAN sur TIAGo |

---

## 15. Décisions architecturales clés

- **Code MAGICIAN original non modifié** — extensions dans `tiago_integration/` uniquement
- **RTAB-Map comme source de pose** — loop closure déjà intégré, pas d'odométrie brute
- **TSDF borné** — remplace le `vstack` + reset aléatoire de `fill_surface_scene` (croissance linéaire ~580k pts/100 poses)
- **`voxel_deduplicate` insuffisant seul** — ne résout pas le reset ni la croissance mémoire
- **KISS-ICP écarté** — LiDAR only, incompatible RGB-D
- **Proxy coverage metric** — quand pas de mesh GT : fraction poses visitées / total

---

## 16. Setup Linux GPU — archivé

Configuration one-shot de la machine tiago-Alienware-m15 (RTX 2070, CUDA 12.1, cloudspace Python 3.9).

→ Détails complets + obstacles rencontrés : [docs/linux_gpu_setup.md](docs/linux_gpu_setup.md)
