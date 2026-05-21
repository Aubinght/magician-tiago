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
| **4** | [Maillons 1 & 2 — bridge](#4-maillons-1--2--magician_bridgepy) | Référence technique |
| **4b** | [Maillon 4 — capture réelle](#4b-maillon-4--capture-réelle-dans-la-boucle-magician-2026-05-16) | Référence technique |
| **5** | [Constantes calibrées](#5-constantes-calibrées-2026-05-13--sur-tiago-réel) | Référence |
| **6** | [Caméra](#6-caméra) | Référence |
| **7** | [CICP abandonné](#7-pipeline-cicp--archivé) | Archive → `docs/` |
| **8** | [Capture FK](#8-capture-fk--capture_rgbd_with_pose_fk) | Référence technique |
| **9** | [Navigation](#9-navigation--précision-et-problèmes) | 🔴 Actif |
| **9b** | [Bug beam search — pose dupliquée](#9b-bug-beam-search--pose-dupliquée-2026-05-21) | Correctif |
| **10** | [Services autonomes TIAGo](#10-services-autonomes-tiago--état-2026-05-19) | Référence |
| **11** | [Scripts post-traitement 3D](#11-scripts-post-traitement-3d-tools) | Référence |
| **11b** | [Qualité reconstruction](#11b-qualité-reconstruction--résumé) | Résumé → `docs/` |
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
├── __init__.py                       — Exports publics du package
├── magician_planning_tiago.py        — compute_magician_trajectory_tiago (drop-in)
│                                       Maillon 4 complet (2026-05-16)
├── capture_provider.py               — CaptureResult, CaptureFn, CameraIntrinsics,
│                                       RobotCaptureProvider, ScanLogCaptureProvider
├── frame_integration.py              — integrate_capture() : CaptureResult → TSDF + .pt
├── testing.py                        — FakeNavigationBridge (dry run / CI)
├── tsdf_fusion.py                    — TSDFFusion (GPU/CPU), voxel_deduplicate
├── rtabmap_pose.py                   — RtabmapPoseWrapper (TF → extrinsèque 4×4 + R/T PyTorch3D)
├── depth_conversion.py               — png_depth_to_pt() : PNG uint16 → format .pt MAGICIAN
├── room_settings_generator.py        — Génère settings.json scène réelle
├── room_scan_manual.py               — Scan manuel REPL → scan_log.json
├── fusion_cicp.py                    — Prototype CICP (abandonné — voir docs/cicp_pipeline.md)
└── experiments/                      — Scripts de test abandonnés (CICP, TSDF initial)

tiago_commandes/
├── main.py                           — REPL principal (SSH + commandes interactives)
├── magician_bridge.py                — Maillons 1 et 2 (navigate_to, conversion goal,
│                                       MagicianTiagoBridge avec last_goal)
├── calibration_wizard.py             — Wizard interactif de calibration
├── tiago_controller/
│   ├── client.py                     — TiagoClient (SSH/SFTP via paramiko)
│   ├── exploration/
│   │   ├── movement.py               — MovementController (cmd_vel, goto_safe, set_pose)
│   │   └── exploration.py            — ExplorationManager
│   └── perception/
│       ├── camera.py                 — CameraInterface
│       ├── capture_pose.py           — capture_rgbd_with_pose() (legacy)
│       └── perception.py             — SceneReconstructor (placeholder)
└── telecommande/
    └── capture_rgbd_pose.py          — capture_rgbd_with_pose_fk() ← méthode par défaut

tools/
├── make_mesh_from_scan.py            — Mesh Poisson depuis scan_final.ply
├── refusion_hires.py                 — Re-fusion TSDF haute résolution depuis scan_log.json
├── correct_and_refuse.py             — Correction poses par détection sol + re-fusion
└── generate_video.py

tiago_integration/run_dry_run.py      — Dry run complet (FakeNavigationBridge + ScanLog)
tiago_integration/run_real.py         — *** Boucle MAGICIAN sur robot réel (2026-05-19) ***

data/scenes/tiago_room/
├── settings.json                     — Bornes pièce (4×2.5×6 m), grilles, start pos
├── occupied_pose.pt                  — 70 poses, toutes libres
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
conda activate cloudspace
python tiago_integration/run_real.py \
  --host 10.68.0.1 \
  --n_poses 5 \
  --output_dir output_real/
# interactive=True par défaut :
#   [ENTRÉE] confirmer → navigation + capture (pose_i++)
#   [s]      passer   → PAS de navigation, PAS de capture, pose_i++ quand même,
#                       pose blacklistée (_skipped_poses) pour ce run uniquement.
#                       Différence vs échec nav : _failed_base_keys n'est PAS mis à jour
#                       → les autres orientations à la même position robot restent proposables.
#   [v]      voir nuage → ouvre Open3D (bloquant jusqu'à fermeture fenêtre)
#   [q]      quitter   → arrêt propre, génère PLY + mesh
# --no_interactive pour mode autonome total
# À la fin : génère automatiquement scan_final_hires_v02cm.ply + mesh dans output_dir/
```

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
Agrège les fonctions. `bridge.execute_goal(magician_pose)` → **navigation seule** (plus de set_head_tilt ici depuis 2026-05-19).

La commande tête est désormais gérée par `head_capture_context` au moment de la capture.

**Attribut `last_goal`** (ajouté 2026-05-16) : après chaque `execute_goal()`, `bridge.last_goal` contient le `TiagoGoal` exécuté. Permet à `compute_magician_trajectory_tiago` de récupérer `head_tilt_rad` pour le gate de stabilisation de la capture suivante.

### `head_capture_context(client, tilt_rad, pan_rad=0.0)` — context manager (2026-05-19)
Séquence atomique disable → set_head_tilt → capture → retour neutre → restart :
```python
with head_capture_context(client, tilt_rad):
    result = capture_and_integrate(...)
```
Interne :
1. `_pal_startup_call(client, "stop", "head_manager")` — désactive via rosservice call
2. `set_head_tilt(tilt_rad)` — commande la tête
3. `yield` — capture
4. `[finally]` `set_head_tilt(0.0)` → tête revient à 0°, puis `_pal_startup_call(..., "start", ...)`

Utilisé dans `room_scan_manual.py` (navigate_and_capture + navigate_and_capture_safe) et `RobotCaptureProvider.__call__()`.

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

### Modules et rôles

| Module | Classe / Fonction | Rôle |
|---|---|---|
| `capture_provider.py` | `CaptureResult` | TypedDict : translation, quaternion, rgb_path, depth_path, head_joints, pose_source |
| `capture_provider.py` | `CaptureFn` | Protocol (callable) que doit respecter tout provider |
| `capture_provider.py` | `CameraIntrinsics` | Dataclass intrinsèques Orbbec Astra S (fx=521.82, fy=521.83, cx=331.75, cy=236.73) |
| `capture_provider.py` | `RobotCaptureProvider` | Production : wraps `capture_rgbd_with_pose_fk()` |
| `capture_provider.py` | `ScanLogCaptureProvider` | Dry run : replay séquentiel depuis `scan_log.json` |
| `frame_integration.py` | `integrate_capture()` | CaptureResult → `TSDFFusion.integrate()` + `png_depth_to_pt()` → .pt path |
| `testing.py` | `FakeNavigationBridge` | Test double : `execute_goal()` retourne True sans SSH, expose `last_goal` |
| `rtabmap_pose.py` | `get_pytorch3d_RT(device)` | Extrait R (1,3,3) et T (1,3) en convention PyTorch3D depuis translation+quaternion |

### Convention PyTorch3D pour R, T

PyTorch3D utilise la convention row-vector : `X_view = X_world @ R + T`.
Donc `R = R_wc` (rotation caméra→monde = `cam_in_world[:3,:3]`) et `T = extrinsic[:3,3]` (= `–R_cw @ position_monde`).

```python
cam_in_world = pose_to_matrix(translation, quaternion)
extrinsic    = invert_transform(cam_in_world)
R_pytorch3d  = cam_in_world[:3, :3]   # R_wc
T_pytorch3d  = extrinsic[:3, 3]       # –R_cw @ t_world
```

### Mode simulation (inchangé)

Quand `bridge=None` ou `capture_fn=None`, la boucle est **identique à l'originale** :
`process_simulation_frame()` → `load_current_frame_perfect_depth()` + `camera.capture_image(mesh)`.

### Dry run validé (2026-05-19)

**Validé :** conversion PNG→.pt, boucle capture complète, resize 480×640→256×456, beam search sur données réelles, goals dans le bon espace de coordonnées.

**Non validé (nécessite le robot réel) :** cohérence géographique des goals, qualité poses R/T, comportement sur obstacle.

### Coverage metric

Sans mesh GT : `current_cov = n_poses_visitées / total_poses_grille` — proxy mécanique, pas une mesure de volume 3D.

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

### Translation FK avec head tilt — RÉÉVALUÉ 2026-05-21

Expérimentation 2026-05-19 sur position fixe, yaw=0° :
- tilt=+40° : position caméra x=0.145 m ; tilt=0° : x=0.242 m → décalage ~10 cm en X

**Analyse géométrique (2026-05-21) :** à partir des 86 frames du scan 20/05_18h33, en comparant les paires de frames à même position base avec tilt différent :
- ΔZ(tilt=+30°) = +3.7 cm, ΔZ(tilt=−30°) = −5.7 cm (mesures cohérentes sur ~10 paires)
- Résolution du système → axe head_2_joint à **9.4 cm devant** et **7.5 cm sous** la caméra
- Prédiction géométrique pour tilt=+30° : Δforward=5.0 cm, Δup=3.7 cm → **correspond aux observations**
- Prédiction pour tilt=+40° : Δforward≈7 cm (pas 2-3 cm comme estimé initialement)

**Conclusion :** le FK semble **géométriquement correct** — la caméra se déplace physiquement quand la tête tourne autour d'un axe décalé de 9-10 cm. La "translation excessive" initialement supposée était une mauvaise estimation des valeurs attendues. Le TSDF reçoit la vraie pose 6DOF à chaque frame et devrait correctement merger les frames avec et sans tilt.

L'expérience des 10 cm (2026-05-19) incluait peut-être un drift AMCL entre les deux captures (navigations distinctes). À re-vérifier sur position fixe + captures tilt=0°/30°/−30° sans navigation intermédiaire.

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
  --voxel 0.01 --depth-max 3.0 --mask-rows 62 128 --no-mesh --no-view
# Options : --voxel | --depth-max | --mask-rows R1 R2 | --max-tilt-deg | --max-frames N | --no-mesh | --no-view
```

**`tools/correct_and_refuse.py`** — Correction poses par détection sol + re-fusion
```bash
conda activate cloudspace && python tools/correct_and_refuse.py output_scan/scan_log.json --no-view
```

**Environnement :** Linux = `conda activate cloudspace` / Mac = `python3`.

---

## 11b. Qualité reconstruction — résumé

**Commande optimale (validée 2026-05-21) :**
```bash
# Nuage
python3 tools/refusion_hires.py scan_log.json \
  --voxel 0.01 --depth-max 3.0 --mask-rows 62 128 --no-mesh --no-view
# Mesh
python3 tools/make_mesh_from_scan.py \
  scan_final_hires_v01cm_dmax30dm_norows62-128.ply \
  --depth 7 --density-quantile 0.35 --std-ratio 1.5 --no-view --output mesh.ply
```

**Artefact barre IR Orbbec Astra S :**
~65 lignes horizontales (pleine largeur, y≈64–122, position variable) avec profondeur faussement plate (1–3 m). Artefact matériel IR structuré.
- Post-traitement : `--mask-rows 62 128` dans `refusion_hires.py`
- **Temps réel (MAGICIAN) : corrigé dans `process_real_frame()` (2026-05-21)** — `mask[:, 62:128, :, :] = False` avant resize. Sans ce correctif : ~38 000 faux points/frame polluent `covered_scene`, `surface_scene` et SconeOcc → beam search biaisé vers les zones "derrière" la barre.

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
