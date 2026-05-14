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
├── tsdf_fusion.py                    — TSDFFusion (GPU/CPU), voxel_deduplicate
├── rtabmap_pose.py                   — RtabmapPoseWrapper (TF → extrinsèque 4×4)
├── magician_planning_tiago.py        — compute_magician_trajectory_tiago (drop-in)
├── depth_conversion.py               — PNG uint16 → format .pt MAGICIAN (Maillon 3)
├── room_settings_generator.py        — Génère settings.json scène réelle
├── test_tsdf_fusion.py
├── __init__.py
└── RTAB_MAP_fusion/
    ├── test_tsdf_fusion_reel_RTABMAP.py       — TSDF pur, sans ICP
    ├── test_tsdf_fusion_reel_RTABMAP_colored_icp.py  — prototype comparatif
    └── fusion_cicp.py                         — *** pipeline de production ***

tiago_commandes/
├── main.py                           — REPL principal (SSH + commandes interactives)
├── magician_bridge.py                — Maillons 1 et 2 (navigate_to + conversion goal)
├── calibration_wizard.py             — Wizard interactif de calibration
├── tiago_controller/
│   ├── client.py                     — TiagoClient (SSH/SFTP via paramiko)
│   ├── exploration/
│   │   ├── movement.py               — MovementController (cmd_vel, goto_safe, set_pose)
│   │   └── exploration.py            — ExplorationManager
│   └── perception/
│       ├── camera.py                 — CameraInterface (capture_image, capture_rgbd)
│       ├── capture_pose.py           — capture_rgbd_with_pose()
│       └── perception.py             — SceneReconstructor (placeholder)
└── telecommande/
    └── capture_rgbd_pose.py          — capture_rgbd_with_pose_fk() ← méthode par défaut

tools/
├── make_mesh_from_scan.py            — Mesh Poisson depuis scan_final.ply
├── refusion_hires.py                 — Re-fusion TSDF 2 cm depuis scan_log.json
├── correct_and_refuse.py             — Correction poses par détection sol + re-fusion
└── generate_video.py

data/scenes/tiago_room/
├── settings.json                     — Bornes pièce (4×2.5×6 m), grilles, start pos
├── occupied_pose.pt                  — 70 poses, toutes libres
configs/test/test_tiago_room_config.json
```

---

## 3. État des maillons (2026-05-14)

| Maillon | Description | État |
|---|---|---|
| **1** | `navigate_to(x, y, theta)` → bool | **Implémenté** — `magician_bridge.py` |
| **2** | Conversion goal MAGICIAN → commande TIAGo | **Implémenté + calibré** (2026-05-13) |
| **3** | Conversion depth PNG → format .pt MAGICIAN | **Implémenté** — `depth_conversion.py` |
| **4** | Remplacement `camera.capture_image(mesh)` | **Partiel** — navigation branchée, capture réelle à câbler |
| **5** | Branchement TSDF → `fill_surface_scene` | **Implémenté** — `magician_planning_tiago.py` |
| **FK** | Pose caméra robuste (stabilisation tête + FK explicite) | **Implémenté** (2026-05-14) |

**Priorité actuelle : Maillon 4 (capture)** — dans `compute_magician_trajectory_tiago`, remplacer `process_current_frame()` (simulation) par `capture_rgbd_with_pose_fk → tsdf.integrate → png_depth_to_pt`.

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
Agrège les fonctions. `bridge.execute_goal(magician_pose)` → navigate_to + set_head_tilt.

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

## 7. Pipeline de fusion — fusion_cicp.py (production)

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

---

## 9. Navigation — précision et problèmes

### Précision mesurée (2026-05-13)
`go 1 1 0` → réel `0.859 0.927 -0.002` → erreur ~14 cm X, ~7 cm Y.
Tolérable : pas de confusion de cellule MAGICIAN (grille ~60-70 cm >> 14 cm). Reconstruction TSDF non affectée (RTAB-Map fournit la pose réelle).

### goto vs goto_safe — différences structurelles

`goto` (`aller_a.py`) : `send_goal → wait_for_result`. Simple.

`goto_safe` : trois différences critiques :
1. `set_pal_safety(False)` avant le goal
2. `safe_dist=0.6 m` — si obstacle < 60 cm PENDANT la nav, goal annulé + recul → robot s'arrête n'importe où
3. PREFLIGHT `make_plan tolerance=0.1` — exit silencieux si pas de plan global

**Si `goto_safe` échoue :** chercher `NAVIGATE_RESULT:STOPPED_BY_OBSTACLE` dans les logs SSH. Envisager de réduire `safe_dist` (0.6 m très conservateur pour indoor).

### Poses inaccessibles — solutions

**Solution 1 (implémentée)** dans `magician_planning_tiago.py` : `execute_goal()` conditionné, `update_camera` seulement si succès → pose non marquée visitée en cas d'échec.

**Solution 2 (future) — blacklist dynamique :**
- Sur échec : `camera.pose_is_occupied[key] = True`
- Réactiver `check_if_pose_is_valid` dans `macarons/utility/macarons_utils.py:3967`
- Réactiver `check_if_pose_is_occupied` dans beam search `macarons_utils.py:3643`
- Seuil recommandé : blacklist après 2 échecs

**Solution 3 (future) :** capturer depuis la position réelle même si goal manqué → `update_camera(nearest_idx(rtabmap_pose))`.

---

## 10. Services autonomes TIAGo — à investiguer

### Head manager / gaze controller
TIAGo remonte sa tête après `set_head_tilt` — un nœud PAL reprend le contrôle.

**À vérifier sur le robot :**
```bash
rosservice list | grep -iE 'gaze|head|neck'
rosnode list | grep -iE 'gaze|head|manager'
```

**Solution envisagée :** appeler `/disable_gaze` (ou `/disable_neck`) avant `capture_and_integrate()`, puis `/enable_neck` après.

**Pattern PAL général :**
```bash
rosservice call /pal_startup_control/stop "{name: 'head_manager'}"
# ... faire la capture ...
rosservice call /pal_startup_control/start "{name: 'head_manager'}"
```

### Autres services autonomes potentiellement actifs
- **Face tracking** : nœud MediaPipeRos → commandes tête autonomes
- **Person following** : navigation autonome si activé
- **`pal_base_safety`** : déjà géré dans `goto_safe.py` via `set_pal_safety(False/True)`

---

## 11. Scripts post-traitement 3D (tools/)

Créés pour travailler sans le robot sur des scans existants.

**`tools/make_mesh_from_scan.py`** — Mesh Poisson depuis `scan_final.ply`
```bash
python3 tools/make_mesh_from_scan.py output_scan/13_05_20h40/scan_final.ply
```

**`tools/refusion_hires.py`** — Re-fusion TSDF 2 cm (vs 4 cm par défaut → ×4.7 points)
```bash
python3 tools/refusion_hires.py output_scan/13_05_20h40/scan_log.json
```

**`tools/correct_and_refuse.py`** — Correction poses par détection du plan sol + re-fusion
```bash
python3 tools/correct_and_refuse.py output_scan/13_05_20h40/scan_log.json --no-view
```
Pipeline : RANSAC sol global → correction Z + pitch/roll par frame (si écart > 5 mm, sol dans ±12 cm de ref_z) → TSDF 2 cm.

**Environnement Python :** `python3` (open3d installé ici, pas dans l'env `ml`).

---

## 12. Modules TIAGo disponibles non exploités (pistes futures)

| Module | Piste | Priorité |
|---|---|---|
| `/joint_states` | Pose caméra déterministe : `map→base` (AMCL ~2 cm) + `/joint_states` (encodeurs exacts) + URDF → remplace RTAB-Map pour la pose caméra | Haute |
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

## 15. Décisions architecturales clés

- **Code MAGICIAN original non modifié** — extensions dans `tiago_integration/` uniquement
- **RTAB-Map comme source de pose** — loop closure déjà intégré, pas d'odométrie brute
- **TSDF borné** — remplace le `vstack` + reset aléatoire de `fill_surface_scene` (croissance linéaire ~580k pts/100 poses). TSDF = intégration incrémentale propre, bornée, alignée sur les bornes fixes de la `Scene` MAGICIAN
- **`voxel_deduplicate` insuffisant seul** — ne résout pas le reset ni la croissance mémoire
- **KISS-ICP écarté** — LiDAR only, incompatible RGB-D
- **Proxy coverage metric** — quand pas de mesh GT : fraction poses visitées / total
