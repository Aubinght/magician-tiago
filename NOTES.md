# MAGICIAN on TIAGo: project notes

> Ce fichier est le carnet du projet, partagé entre machines.
> **Toujours consulter et mettre à jour ce fichier**.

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
├── fusion_cicp.py                    — Prototype CICP (2 frames hardcodées, abandonné)
└── experiments/                      — Scripts de test abandonnés (CICP, TSDF initial)
    ├── test_tsdf_fusion_reel_RTABMAP          — test TSDF avec poses RTAB-Map
    ├── test_tsdf_fusion_reel_RTABMAP_colored_icp.py
    ├── test_tsdf_fusion.py
    ├── test_tsdf_fusion_reeles
    └── results/                      — PLY produits lors des expériences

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
├── refusion_hires.py                 — Re-fusion TSDF 2 cm depuis scan_log.json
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

### Dry run

```bash
conda activate cloudspace
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log output_scan/13_05_20h40/scan_log.json \
  --output_dir output_dry_run/ \
  --n_poses 5
```

Résultat : `output_dry_run/dry_run_summary.json` + fichiers `frame_NNNN.pt` + TSDF intégré.

### Dry run validé (2026-05-19) — ce qui a été confirmé

**Validé :**
- Conversion PNG uint16 → `.pt` correcte (26 frames scan_log toutes lisibles)
- Boucle capture complète sans crash : `ScanLogCaptureProvider` → `integrate_capture()` → `.pt`
- Resize automatique 480×640 → 256×456 (résolution MAGICIAN) dans `process_real_frame`
- Beam search opérationnel sur données réelles (10 étapes, ~90–99 candidats par étape)
- Goals de navigation dans le bon espace de coordonnées tiago_room
- Interface `FakeNavigationBridge` / `capture_fn` correcte

**Non validé (nécessite le robot réel) :**
- Cohérence géographique des goals (MAGICIAN propose-t-il des vues sensées ?)
- Qualité des poses R/T RTAB-Map dans le référentiel MAGICIAN
- Comportement sur obstacle / navigation échouée en conditions réelles

### Coverage metric — comment elle est calculée

Sans mesh GT (cas réel), la coverage est une **proxy** :
```python
current_cov = n_poses_visitées / total_poses_grille   # ex. 1/70, 2/70, …
```
Elle augmente mécaniquement de 1/70 par pose réussie.
Ce n'est **pas** une mesure de volume 3D reconstruit.

Pour une vraie métrique : extraire le nuage TSDF et mesurer le volume — non implémenté.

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

## 7. Pipeline de fusion — fusion_cicp.py (prototype abandonné)

```
Poses RTAB-Map (translation + quaternion)
    → RtabmapPoseWrapper → extrinsic_0, extrinsic_1
    → T_01_init = E0 @ inv(E1)          ← init Colored ICP
    → Colored ICP (Open3D) → T_refined, fitness
    → extrinsic_1_refined = inv(T_refined) @ E0
    → TSDFFusion.integrate() × N frames
    → extract_point_cloud() → points monde (N, 3)
    → colorize() multi-frame → 100% couverture
    → merged_cicp.ply
```

**Colored ICP — paramètres :**
- Downsample : voxel_size × 2 = 2 cm
- Max correspondence : voxel_size × 10 = 10 cm
- Normales : rayon 6 cm, max 30 voisins, max 100 itérations

**Colorisation multi-frame :** stratégie "premier vu = couleur conservée". Transformation monde → repère caméra avant projection (bug connu : ne pas projeter les points monde directement avec les intrinsèques).

**Statut Colored ICP :** sur paires ~5 cm déplacement, RTAB-Map est fiable et l'ICP diverge (fitness 0.18–0.34, correction ~15 cm pour ~5 cm déplacement). Utile sur déplacements > 15 cm avec bon chevauchement (fitness > 0.5). Relancer `calibration_wizard.py` en mesurant la distance réelle (étape 3) pour statuer définitivement.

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

**Règle TIAGo natif (vérifiée expérimentalement) :**
- `head_2_joint` **positif** → tête **monte** (regard vers le haut, z caméra augmente)
- `head_2_joint` **négatif** → tête **descend** (regard vers le bas, z caméra diminue)
- `HEAD_TILT_SIGN = -1` dans `magician_bridge.py` : MAGICIAN `elev_deg > 0` (regard bas) → joint négatif ✓
- `room_scan_manual` : `head_tilt_deg` passé directement, **positif = vers le haut** (convention TIAGo native)
- Le neutre réel du robot : head_2 ≈ −0.015 rad (pas exactement 0)

### Erreur FK avec head tilt important — ⚠ NE PAS UTILISER POUR SCAN

Expérimentation 2026-05-19 sur position fixe, yaw=0° :
- tilt=+40° : position caméra x=0.145 m
- tilt=0° : position caméra x=0.242 m
- **Décalage de ~10 cm en X** — bien supérieur aux 2-3 cm attendus géométriquement

Cause probable : l'axe head_2_joint est ~15 cm devant ET ~9 cm sous la caméra dans l'URDF, créant une erreur systématique de position quand le tilt est grand. La **rotation** FK est correcte (up_z=-1.0 stable), seule la **translation** est fausse.

**Conséquence :** les captures avec |tilt| > ~10° créent des artefacts majeurs dans le TSDF (plans dédoublés, surfaces inclinées). **Ne pas utiliser le head tilt pour les scans TSDF** jusqu'à calibration de l'offset axe-caméra.

**Workaround :** `refusion_hires.py --max-tilt-deg 10` exclut automatiquement les frames inclinées.

---

## 9. Navigation — précision et problèmes

### Précision mesurée (2026-05-13)
`go 1 1 0` → réel `0.859 0.927 -0.002` → erreur ~14 cm X, ~7 cm Y.
Tolérable : pas de confusion de cellule MAGICIAN (grille ~60-70 cm >> 14 cm).

### Drift AMCL par navigation — MESURÉ 2026-05-19

**3-7 cm de drift positionnel par appel `go`** (navigation MoveBase). Confirmé en comparant les FK de frames capturées au même point physique à des moments différents :
- Frame 4 (yaw=-30°, post-reset) : erreur Y ≈ 6.5 cm
- Frame 7 (yaw=+30°, post-reset, 3 navigations plus tard) : erreur X ≈ 3.6 cm

**Impact sur le merge TSDF :** décalage 3-7 cm entre frames crée des plans dédoublés visibles (~7-10 cm d'écart sur un mur à 2 m). Les frames capturées au même **instant de navigation** (même `go`) se mergent proprement ; les frames de navigations différentes peuvent diverger.

**Règle critique pour room_scan_manual :** pour capturer plusieurs yaw depuis le même point, utiliser `turn` + `capture` au lieu de plusieurs `go` :
```
Scan> go 0 0 0        ← une seule navigation MoveBase
Scan> capture         ← yaw=0°
Scan> turn -30        ← rotation sur place via cmd_vel (pas de drift AMCL)
Scan> capture         ← yaw=-30°
Scan> turn 60         ← vers yaw=+30°
Scan> capture         ← yaw=+30°
```
`turn` utilise `cmd_vel` directement → AMCL ne recalcule pas de goal → drift quasi nul entre captures.

### Impact drift AMCL sur MAGICIAN autonome

**Moins grave que room_scan_manual** car MAGICIAN visite des positions différentes à chaque itération (pas de double-scan du même point). 3-7 cm de drift < 10% d'une cellule grille (60-70 cm) → pas de confusion cellule.

**Risque sur runs longs (>20 poses) :** le drift s'accumule. Après 30 navigations, erreur absolue potentielle >15 cm → le TSDF peut croire avoir couvert des zones non scannées, ou créer des artefacts sur les zones revisitées.

**Fix prioritaire :** brancher le FK sur RTAB-Map loop closure plutôt qu'AMCL seul (voir section 12 — `/rtabmap/info`). RTAB-Map corrige la dérive accumulée via loop closure.

### goto vs goto_safe — différences structurelles

`goto` (`aller_a.py`) : `send_goal → wait_for_result`. Simple.

`goto_safe` : trois différences critiques :
1. `set_pal_safety(False)` avant le goal
2. `safe_dist` (défaut 0.15 m dans room_scan_manual) — si obstacle < safe_dist PENDANT la nav, goal annulé + recul → robot s'arrête n'importe où
3. PREFLIGHT `make_plan tolerance=0.1` — exit silencieux si pas de plan global

**Fixes appliqués (2026-05-16) :**
- `head_cb` (caméra profondeur) **désactivé** dans `goto_safe.py` — hypothèse faux positif quand tête inclinée, lasers front/rear suffisants. Réactiver si collision non détectée par les lasers.
- `STOPPED_BY_OBSTACLE` dans `room_scan_manual` → **pas de capture**, `return False`. Le robot reste à sa position intermédiaire (RTAB-Map maintient la localisation), la pose n'est pas marquée visitée, MAGICIAN choisit une autre vue.

**Si `goto_safe` échoue :** chercher `NAVIGATE_RESULT:STOPPED_BY_OBSTACLE:trigger=front/rear` dans les logs SSH.

### Poses inaccessibles — solutions

**Solution 1 (implémentée, 2026-05-19)** dans `magician_planning_tiago.py` :
- `execute_goal()` conditionné, `update_camera` seulement si succès.
- Sur échec : `_skipped_poses.add(_pose_key(next_idx))` → pose exclue du beam search pour ce run.
- Sur échec : `_failed_base_keys.add(_base_key(pose_arr))` → **toutes les poses avec même (X_mag, Y_mag, azim_deg)** exclues aussi (même position robot, head tilt différent → aussi inaccessibles).
- Sur échec : `continue` → `pose_i` n'est **pas** incrémenté. `--n_poses N` = N captures réussies, pas N tentatives.
- `_base_key(pose_arr)` = `(round(X,2), round(Y,2), round(azim,2))` — les 3 coordonnées qui déterminent la position de la base.

**Solution 2 (future) — blacklist via camera.pose_is_occupied :**
- Sur échec : `camera.pose_is_occupied[key] = True`
- Réactiver `check_if_pose_is_valid` dans `macarons/utility/macarons_utils.py:3967`
- Réactiver `check_if_pose_is_occupied` dans beam search `macarons_utils.py:3643`
- Seuil recommandé : blacklist après 2 échecs

**Solution 3 (future) :** capturer depuis la position réelle même si goal manqué → `update_camera(nearest_idx(rtabmap_pose))`.

---

## 10. Services autonomes TIAGo — état 2026-05-19

### Head manager — ⚠ PARTIELLEMENT RÉSOLU

**Problème :** `/pal_head_manager` reprenait le contrôle de la tête après `set_head_tilt`, causant des tz aberrants dans les poses capturées.

**Solution implémentée :** `head_capture_context` + `_pal_startup_call` dans `magician_bridge.py`.

**`_pal_startup_call(client, action, name)` — détails implémentation :**
```bash
# Implémentation : rosservice call via overlay PAL gallium
bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/{action} "{yaml}"'

# Stop : champ "app" (confirmé fonctionnel 2026-05-19)
rosservice call /pal_startup_control/stop "{app: head_manager}"
# → result: "head_manager stopped successfully"

# Start : champs "app" + "args" (args doit être string, pas liste)
rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"
```

**À NE PAS FAIRE :**
- `rosnode kill /pal_head_manager` — PAL ne redémarre pas les nœuds tués → casse `/mm11` → navigation morte jusqu'au restart physique
- `python3 /tmp/script.py` sans sourcer gallium → `pal_startup_msgs` introuvable
- `pal_startup_msgs` est dans `/opt/pal/gallium/lib/python3/dist-packages/` (pas `ferrum`)
- Le champ s'appelle `app` (pas `name`) — vérifié par `rossrv show`

**État pour tilt=0° :** non nécessaire. Le head_manager veut 0°, on commande 0° → pas de conflit. FK gate suffit.
**État pour tilt≠0° :** le stop fonctionne. Si des tz aberrants réapparaissent → vérifier que le start se passe bien aussi.

**Nœud identifié (session 2026-05-19) :** `/pal_head_manager`
→ Voir `tiago_commandes/TIAGO_SERVICES.md` pour la liste complète des services observés.

### AMCL — recalibration après redémarrage robot
Après chaque redémarrage du robot, AMCL initialise à une pose incorrecte (ex: -38° observé).
**Fix systématique avant le premier `go` :**
```
Scan> pose 0 0 0
```
Publie sur `/initialpose` avec covariance faible → AMCL se recale immédiatement.

### Autres services autonomes potentiellement actifs
- **Face tracking** : nœud MediaPipeRos → commandes tête autonomes (non investigué)
- **Person following** : navigation autonome si activé (non investigué)
- **`pal_base_safety`** : déjà géré dans `goto_safe.py` via `set_pal_safety(False/True)`

---

## 11. Scripts post-traitement 3D (tools/)

Créés pour travailler sans le robot sur des scans existants.

**Génération automatique à la fin de `run_real.py` (2026-05-19) :**
`run_real.py` appelle `_auto_generate_3d()` automatiquement après la boucle MAGICIAN :
→ re-fusion TSDF 2 cm → `output_dir/scan_final_hires_v02cm.ply`
→ mesh Poisson depth=7, quantile=0.15 → `output_dir/scan_final_hires_v02cm_mesh.ply`

**`tools/make_mesh_from_scan.py`** — Mesh Poisson depuis un PLY existant
```bash
# Sur Linux (cloudspace)
conda activate cloudspace && python tools/make_mesh_from_scan.py \
  output_scan/13_05_20h40/scan_final.ply \
  --depth 7 --density-quantile 0.15
# Params : --depth (7-11, défaut 9) | --density-quantile (0.05-0.25, défaut 0.05)
# Valeurs recommandées anti-bulles : depth=7, density-quantile=0.15
```

**`tools/refusion_hires.py`** — Re-fusion TSDF 2 cm (vs 4 cm par défaut → ×4.7 points)
```bash
python3 tools/refusion_hires.py output_scan/13_05_20h40/scan_log.json
# Option ajoutée 2026-05-19 :
python3 tools/refusion_hires.py output_scan/scan_log.json --max-tilt-deg 10
# --max-tilt-deg FLOAT : exclut les frames avec |head_tilt| > seuil (degrés) → évite artefacts FK
```
⚠ Attention aux collisions de noms : le script écrase `scan_final_hires_v02cm.ply` à chaque run. Utiliser un dossier de sortie distinct si on veut garder les deux versions (filtré vs complet).

**`tools/correct_and_refuse.py`** — Correction poses par détection du plan sol + re-fusion
```bash
conda activate cloudspace && python tools/correct_and_refuse.py output_scan/13_05_20h40/scan_log.json --no-view
```
Pipeline : RANSAC sol global → correction Z + pitch/roll par frame (si écart > 5 mm, sol dans ±12 cm de ref_z) → TSDF 2 cm.

**Environnement Python (Linux) :** `conda activate cloudspace` — open3d disponible dans cet env.
**Environnement Python (Mac) :** `python3`.

---

## 12. Modules TIAGo disponibles non exploités (pistes futures)

| Module | Piste | Priorité |
|---|---|---|
| `/joint_states` | Pose caméra déterministe : `map→base` (AMCL ~2 cm) + `/joint_states` (encodeurs exacts) + URDF → remplace RTAB-Map pour la pose caméra | Haute |
| RTAB-Map loop closure | Brancher `T_map_base` sur RTAB-Map au lieu d'AMCL → corrige drift cumulatif sur runs longs (>20 poses). **Critique pour MAGICIAN autonome.** | **Haute** |
| Calibration offset axe-tilt/caméra | Mesurer empiriquement le décalage FK pour head tilt (10 cm observé pour 40°) → corriger dans les constantes ou dans `capture_rgbd_with_pose_fk` | Haute |
| Laser complet | Comparer `/scan_raw` avec plan connu → valider pose indépendamment de move_base | Moyenne |
| `/rtabmap/info` | Conditionner capture à nb inliers suffisant (seuil ~30) | Moyenne |
| `/base_imu/data` | Détecter si robot vraiment stabilisé avant capture (pic accélération résiduel) | Basse |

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

## 16. Setup machine Linux GPU (tiago-Alienware-m15) — 2026-05-16

### Configuration matérielle
| Composant | Valeur |
|---|---|
| GPU | NVIDIA GeForce RTX 2070 (8 GB VRAM, compute 7.5 — Turing) |
| CUDA driver | 595.58.03 (CUDA 13.2) |
| OS | Ubuntu Linux, kernel 7.0.0-14-generic |
| Conda env principal | `cloudspace` (Python 3.9) |

### Stack Python validée pour `test_magician_planning.py`
```
torch==2.4.0+cu121          ← CUDA 12.1 vs driver 12.9 = warning mineur seulement
torchvision==0.19.0+cu121
pytorch3d                   ← build depuis source OBLIGATOIRE (voir ci-dessous)
diff_gaussian_rasterization ← build depuis RaDe-GS/submodules/
lmdb
```

### Commandes d'installation (ordre impératif)
```bash
conda activate cloudspace

# 1. Torch
pip install torch==2.4.0+cu121 torchvision==0.19.0+cu121 --index-url https://download.pytorch.org/whl/cu121

# 2. pytorch3d — source OBLIGATOIRE, pas de wheel pré-compilé compatible
#    MAX_JOBS=1 et TORCH_CUDA_ARCH_LIST="7.5" sont INDISPENSABLES pour ne pas crasher la RAM
TORCH_CUDA_ARCH_LIST="7.5" MAX_JOBS=1 pip install "git+https://github.com/facebookresearch/pytorch3d.git@stable" --no-cache-dir

# 3. diff_gaussian_rasterization
pip install RaDe-GS/submodules/diff-gaussian-rasterization/ --no-build-isolation

# 4. Autres dépendances
pip install lmdb
```

### Lancer le test
```bash
conda activate cloudspace
python test_magician_planning.py -c configs/test/test_local_config.json
```

`configs/test/test_local_config.json` est un fichier créé pour ce setup :
- `dataset_path: "./data"` (les scènes sont dans `data/` et non `data/Macarons++/`)
- `numGPU: 0` (index du GPU, pas "pas de GPU")
- `test_scenes: ["neuschwanstein"]` pour tester sur une seule scène

### Obstacles rencontrés et solutions

| Obstacle | Cause | Solution |
|---|---|---|
| `ModuleNotFoundError: torch` | Mauvais env conda (`base` au lieu de `cloudspace`) | `conda activate cloudspace` |
| `libtorch_cpu.so: cannot enable executable stack` | Politique sécurité kernel Linux | Pas rencontré avec torch 2.4.0+cu121 |
| `KeyError: 'allocated_bytes.all.current'` dans `memory_summary()` | Bug torch 2.0.0.post4 CPU-only | Réinstaller torch cu121 — **ne pas modifier macarons_utils.py** |
| `torch.cuda.is_available() = False` | torch 2.0.0.post4 dans cloudspace était un build CPU | Réinstaller torch 2.4.0+cu121 |
| `CUDA error: invalid device ordinal` | `numGPU: 1` dans config = cuda:1, mais un seul GPU | Mettre `numGPU: 0` dans `test_tiago_room_config.json` |
| pytorch3d `undefined symbol` | pytorch3d compilé contre une autre version de torch | Réinstaller pytorch3d depuis source après chaque changement de torch |
| `libcudart.so.11.0: No such file` | Wheel pré-compilé pytorch3d fbaipublicfiles compilé contre CUDA 11 malgré URL `cu121` | **Aucun wheel pré-compilé fiable** — build source uniquement |
| pytorch3d build source crash RAM | Trop de jobs parallèles | `MAX_JOBS=1 TORCH_CUDA_ARCH_LIST="7.5"` |
| `RuntimeError: CUDA version mismatch (11.8 vs 12.9)` | torch+cu118 avec système CUDA 12.9 = mismatch majeur bloquant | Utiliser torch+cu121 (mismatch mineur = warning seulement) |
| `FileNotFoundError: ./data/Macarons++/neuschwanstein` | Config par défaut pointe vers `data/Macarons++/` | Utiliser `configs/test/test_local_config.json` |

### Bugs résolus lors du dry run (2026-05-19)

| Bug | Cause | Fichier corrigé |
|---|---|---|
| `FileNotFoundError: macarons_default_training_config.json` | Chemin hardcodé vers `configs/test/` au lieu de `configs/macarons/` | `run_dry_run.py` |
| `AttributeError: 'NoneType'.verts_list()` | `setup_test_scene(mesh=None)` ne gère pas l'absence de mesh GT | `run_dry_run.py` → `setup_tiago_room_scenes()` local |
| `AttributeError: 'Params' has no 'cell_resolution'` | `cell_resolution` est sur `Scene`, pas `Params` | `run_dry_run.py` → utiliser `test_resolution` |
| `o3c has no attribute 'float16'` | Open3D 0.19 ne supporte pas float16 dans VoxelBlockGrid | `tsdf_fusion.py` → float32 |
| CUDA OOM à l'init TSDF | `block_count=50000` alloue ~4 GB, MAGICIAN occupe déjà le GPU | `tsdf_fusion.py` + `run_dry_run.py` → `use_gpu=False` |
| `RuntimeError: tensor size mismatch 116736 vs 307200` | Caméra réelle 480×640, MAGICIAN attend 256×456 | `magician_planning_tiago.py` → resize bilinear dans `process_real_frame` |
| `ZeroDivisionError` dans `scene_coverage` | gt_scene vide (pas de mesh GT) → division par 0 | `magician_planning_tiago.py` → `try/except ZeroDivisionError` |

### Règle critique
**Ne jamais modifier les fichiers MAGICIAN existants** (`macarons/`, `RaDe-GS/` sauf submodules à recompiler). Tous les patches passent par des fichiers créés dans `tiago_integration/`, `tiago_commandes/`, ou des wrappers racine.

---

## 15. Décisions architecturales clés

- **Code MAGICIAN original non modifié** — extensions dans `tiago_integration/` uniquement
- **RTAB-Map comme source de pose** — loop closure déjà intégré, pas d'odométrie brute
- **TSDF borné** — remplace le `vstack` + reset aléatoire de `fill_surface_scene` (croissance linéaire ~580k pts/100 poses). TSDF = intégration incrémentale propre, bornée, alignée sur les bornes fixes de la `Scene` MAGICIAN
- **`voxel_deduplicate` insuffisant seul** — ne résout pas le reset ni la croissance mémoire
- **KISS-ICP écarté** — LiDAR only, incompatible RGB-D
- **Proxy coverage metric** — quand pas de mesh GT : fraction poses visitées / total
