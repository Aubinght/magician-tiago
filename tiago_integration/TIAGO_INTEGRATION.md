# Intégration TIAGo — État des lieux et feuille de route

| | |
|---|---|
| **Créé le** | 2026-05-08 |
| **Dernière modification** | 2026-05-14 (FK pose capture) |
| **Auteur** | Aubin |

---

## Introduction — Les deux dépôts

### 1. MAGICIAN (ce dépôt)

MAGICIAN est un système de **cartographie 3D active autonome**. Son objectif : étant donné une scène 3D inconnue, planifier automatiquement les meilleures positions de caméra pour la couvrir le plus complètement et le plus rapidement possible.

Il se compose de trois sous-systèmes :
- **MACARONS** (ManyDepth + SconeOcc + SconeVis) — prédit la géométrie non encore observée à partir des images capturées jusqu'ici.
- **RaDe-GS** — rendu de scène par Gaussiennes 3D (Gaussian Splatting).
- **Planificateur beam search** — choisit la prochaine position de caméra (next-best-view) en maximisant la couverture estimée.

**Important — mode simulation uniquement (pour l'instant) :** MAGICIAN suppose qu'une caméra *virtuelle* se déplace librement dans une scène 3D simulée (un mesh `.obj`). À chaque étape, la fonction `camera.capture_image(mesh)` synthétise une image et une carte de profondeur en rendant directement le mesh depuis la pose courante. Il n'y a aucun robot physique impliqué.

### 2. TIAGo Controller (dépôt séparé)

Ce dépôt contient l'ensemble des outils Python développés pour **piloter le robot TIAGo** (PAL Robotics) depuis un PC distant. TIAGo est un robot mobile à bras manipulateur équipé d'une caméra RGB-D **Orbbec Astra S** (confirmé par mesure des intrinsèques) et tournant sous **ROS1 Noetic**.

Il se compose de :
- **`TiagoClient`** — connexion SSH/SFTP au robot, exécution de scripts ROS à distance.
- **`MovementController`** — commandes de vitesse sur la base mobile (`cmd_vel`).
- **`CameraInterface`** — capture d'images RGB et RGB-D, téléchargement sur le PC.
- **`capture_rgbd_with_pose`** — capture RGB-D **avec** la pose caméra simultanée lue depuis l'arbre TF ROS (`map → xtion_depth_optical_frame`).
- **`capture_rgbd_with_pose_fk`** — variante FK : attend la stabilité de la tête, puis calcule la pose comme `T_map_base @ T_base_cam` (deux lookups TF distincts). Retourne aussi `head_joints` (angles encodeurs au moment de la capture) pour audit post-hoc.
- **Scripts de navigation** (`aller_a.py`, `aller_a_odom.py`) — envoi de goals de navigation à MoveBase (planificateur de chemin ROS) pour atteindre une position `(x, y, θ)` dans la carte.

---

## Objectif de l'intégration

**Remplacer la caméra virtuelle de MAGICIAN par TIAGo.**

En simulation, MAGICIAN choisit une position de caméra, synthétise instantanément l'image correspondante depuis le mesh, et recommence. En réel, chaque étape de la boucle doit :

1. Recevoir la prochaine position de caméra recommandée par MAGICIAN.
2. Traduire cette position en un goal de navigation pour TIAGo.
3. Envoyer le goal, attendre que le robot arrive physiquement.
4. Capturer une image RGB-D réelle avec la pose caméra réelle.
5. Intégrer ces données dans un volume TSDF (reconstruction 3D incrémentale).
6. Extraire le nuage de points courant et l'injecter dans MAGICIAN pour la prochaine décision.

---

## État des maillons

| Maillon | Description | État |
|---|---|---|
| 1 | `navigate_to(x, y, theta) → bool` | **Implémenté** (`magician_bridge.py`) |
| 2 | Conversion goal MAGICIAN → commande TIAGo | **Implémenté + calibré** (2026-05-13) |
| 3 | Conversion depth PNG uint16 → format `.pt` MAGICIAN | **Implémenté** (`depth_conversion.py`) |
| 4 | Remplacement de `camera.capture_image(mesh)` | À faire — prochain maillon |
| 5 | Branchement TSDF → `fill_surface_scene` | **Implémenté** (`magician_planning_tiago.py`) |

---

## Détail des maillons

### Maillon 1 — `navigate_to(x, y, theta) → bool` *(implémenté)*

**Ce qui a été fait :** `magician_bridge.py` expose une fonction `navigate_to(x, y, theta)` qui envoie un goal MoveBase via `actionlib.SimpleActionClient`, bloque jusqu'à l'arrivée du robot (ou timeout), et retourne `True`/`False`. Elle encapsule la logique de `aller_a.py`.

---

### Maillon 2 — Conversion goal MAGICIAN → commande TIAGo *(implémenté + calibré)*

**Problème :** MAGICIAN produit un next-best-view sous la forme d'une pose 5D `[X, Y, Z, elev_deg, azim_deg]`. TIAGo est un robot à base 2D avec une tête orientable.

#### Questions posées et réponses

**Q1 — Alignement des origines**
> L'origine du frame `map` de TIAGo au démarrage de la session = origine de l'espace scène MAGICIAN. Les axes sont supposés parallèles. La correspondance exacte des axes horizontaux (MAGICIAN x/z ↔ ROS x/y) est déterminée par calibration physique (voir ci-dessous).

**Q2 — Facteur d'échelle**
> `scene_scale_factor = 10.0` (config MACARONS). Les valeurs dans `settings.json` sont en mètres ; elles sont multipliées par 10 à l'exécution. Formule : `X_physique_m = X_cam_magician / 10.0`.
>
> `V_cam` n'est **pas** un vecteur 3D — c'est `[elevation_degrees, azimuth_degrees]`.

**Q3 — Formule azimut → θ_base**
> Tracé depuis `get_camera_RT` → `get_cartesian_coords` : azim=0° = regard vers +z MAGICIAN. La formule azimut→θ_base est liée à la calibration des axes : une seule mesure physique règle les deux. Deux cas possibles :
> - Si MAGICIAN z ↔ ROS x : `theta_ROS = deg2rad(azim_deg)` (pas d'offset)
> - Si MAGICIAN z ↔ ROS y : `theta_ROS = deg2rad(90 - azim_deg)`

**Q4 — Hauteur de la caméra**
> Choix v1 : ignorer Y de MAGICIAN (hauteur physique TIAGo fixe). Mesurée le 2026-05-13 via `tf echo /base_footprint /xtion_depth_optical_frame` (composante z, robot sur sol plat, tête en position neutre) : **1.1929 m**. Sert à initialiser `Y_init = hauteur_m × scene_scale_factor` dans le `settings.json` de la salle réelle.

**Q5 — Offset caméra-base**
> La caméra n'est pas au centre de la base. Mesuré le 2026-05-13 via `tf echo /base_footprint /xtion_depth_optical_frame` : **offset_x = 0.1852 m, offset_y = 0.1013 m**. Correction appliquée : `X_base = X_cam − R(θ) × offset_xy`.

**Q — Base seule vs base + tête**
> Choix v1 (Option A) : la base pointe toujours dans la direction de l'azimut (`θ_base = f(azim)`). La tête fait uniquement le tilt (`head_2_joint = f(elev)`). `head_1_joint = 0`. Simple, mais chaque changement de direction implique une rotation de la base. Option B (future) : base fixe, tête compense en pan et tilt, limité par le débattement ~±90°.

#### Formule de conversion (convention ZX — confirmée par calibration)

```python
# pose = [X, Y, Z, elev_deg, azim_deg] en unités internes MAGICIAN
s = scene_scale_factor  # = 10.0

# Convention ZX confirmée (calibration_wizard.py, 2026-05-13) :
# MAGICIAN z ↔ ROS x,  MAGICIAN x ↔ ROS y
x_ros   = Z / s
y_ros   = X / s
theta   = deg2rad(azim_deg)

# Tête
head_tilt = deg2rad(elev_deg) * HEAD_TILT_SIGN   # head_2_joint (signe = -1, mesuré)
head_pan  = 0.0                                   # head_1_joint

# Correction offset caméra-base (valeurs mesurées)
x_ros -= cos(theta) * CAMERA_OFFSET_X_M - sin(theta) * CAMERA_OFFSET_Y_M
y_ros -= sin(theta) * CAMERA_OFFSET_X_M + cos(theta) * CAMERA_OFFSET_Y_M
```

**Convention alternative non retenue — MAGICIAN z ↔ ROS y (`theta = deg2rad(90 - azim_deg)`) :**
Éliminée lors de la calibration du 2026-05-13 par `calibration_wizard.py`. Le test consiste à envoyer un goal +0.5 m sur l'axe MAGICIAN z et à observer la direction de déplacement physique du robot. Le déplacement s'est produit sur l'axe ROS x → convention ZX confirmée, l'alternative YX (qui aurait donné un déplacement sur ROS y) est définitivement écartée.

#### Constantes calibrées (2026-05-13 — `calibration_wizard.py`)

| Constante | Valeur mesurée | Méthode |
|---|---|---|
| `AXIS_CONVENTION` | `'ZX'` (confirmé) | Navigation +0.5 m, observation direction physique |
| `CAMERA_HEIGHT_M` | 1.1929 m | TF `/base_footprint → /xtion_depth_optical_frame` (z) |
| `CAMERA_OFFSET_X_M` | 0.1852 m | TF `/base_footprint → /xtion_depth_optical_frame` (x) |
| `CAMERA_OFFSET_Y_M` | 0.1013 m | TF `/base_footprint → /xtion_depth_optical_frame` (y) |
| `HEAD_TILT_SIGN` | `-1` | +0.3 rad → tête monte → signe inversé |

**Relancer la calibration si** la configuration matérielle change ou en cas de doute :
```bash
python3 tiago_commandes/calibration_wizard.py
```

> Documentation complète des conventions dans [CONVENTIONS.md](CONVENTIONS.md).

---

### Maillon 3 — Conversion depth Orbbec Astra S → format `.pt` MAGICIAN *(implémenté)*

**Fichier :** [`depth_conversion.py`](depth_conversion.py)

**Fonction principale :** `png_depth_to_pt(depth_png_path, rgb_png_path, R, T, save_path, zfar, scene_scale_factor=10.0, depth_scale=1000.0)`

**Ce qu'elle fait :**
- Lit le PNG depth avec `cv2.IMREAD_UNCHANGED` (obligatoire pour préserver les 16 bits)
- Vérifie que le dtype est bien `uint16`
- Convertit : mm → mètres (`/ depth_scale`) → unités MAGICIAN (`× scene_scale_factor`)
- Pixels `depth=0` (pas de retour) → `-1` (convention MAGICIAN pour pixel invalide)
- Pixels au-delà de `zfar` → `-1`
- Lit le RGB (BGR→RGB, `[0,255]` → `[0.0,1.0]`)
- Sauvegarde un dict `.pt` avec les clés `rgb, zbuf, mask, R, T, zfar`

**Format de sortie :**

| Clé | Shape | Type | Description |
|---|---|---|---|
| `rgb` | `(1, H, W, 3)` | float32 [0,1] | Image RGB |
| `zbuf` | `(1, H, W, 1)` | float32 | Profondeur en unités MAGICIAN, -1 si invalide |
| `mask` | `(1, H, W, 1)` | bool | True où `zbuf > -1` |
| `R` | `(1, 3, 3)` | float32 | Rotation PyTorch3D |
| `T` | `(1, 3)` | float32 | Translation PyTorch3D |
| `zfar` | scalar | float | Portée max (unités MAGICIAN) |

**Paramètres caméra de référence :**

| Paramètre | Valeur |
|---|---|
| Modèle | Orbbec Astra S |
| FX / FY | 521.82 / 521.83 |
| CX / CY | 331.75 / 236.73 |
| Encodage depth | PNG uint16, valeur en mm |
| DEPTH_SCALE | 1000 |
| Frame TF caméra | `xtion_depth_optical_frame` |
| Chaîne TF complète | `map → odom → base_footprint → base_link → head_1_link → head_2_link → xtion_link → xtion_depth_frame → xtion_depth_optical_frame` |

---

### Maillon 4 — Remplacement de `camera.capture_image(mesh)` *(à faire)*

**Problème :** dans [`magician_planning_tiago.py`](magician_planning_tiago.py), `camera.capture_image(mesh)` synthétise une image depuis le mesh 3D simulé. En réel, cette ligne doit être remplacée par la séquence :

```python
# Maillon 1 — déplacer TIAGo
navigate_to(x_ros, y_ros, theta)

# Capturer RGB-D + pose réelle
rgb, depth, pose = capture_rgbd_with_pose()

# Intégrer dans le volume TSDF
extrinsic = RtabmapPoseWrapper(pose).get_extrinsic()
tsdf.integrate(depth, rgb, extrinsic)

# Sauvegarder au format MAGICIAN (Maillon 3)
png_depth_to_pt(depth_path, rgb_path, R, T, save_path, camera.zfar)
```

Le point d'insertion est marqué dans le code par un commentaire `# MAILLON 4 — NOT YET IMPLEMENTED`.

**Dépend de :** Maillon 1 (navigate_to), Maillon 2 (formule de conversion), Maillon 3 (depth_conversion.py).

---

### Maillon 5 — Branchement TSDF → `fill_surface_scene` *(implémenté)*

**Fichier :** [`magician_planning_tiago.py`](magician_planning_tiago.py)

**Ce qui a été fait :** ajout du paramètre `tsdf=None` à `compute_magician_trajectory_tiago`. Quand `tsdf` est fourni :

```python
tsdf_pts = tsdf.extract_point_cloud()       # (N,3) mètres, frame ROS map
tsdf_pts = tsdf_pts.to(device)
surface_pts = tsdf_pts * params.scene_scale_factor  # → unités internes MAGICIAN
fill_surface_scene(surface_scene, surface_pts, ...)
```

Quand `tsdf=None` (simulation) : fallback sur `voxel_deduplicate(full_pc)`.

**TODO restant :** appliquer la permutation d'axes ROS→MAGICIAN (convention ZX confirmée) dans le bloc TSDF de `magician_planning_tiago.py:138`. Commentaire `# TODO (after axis calibration)` en place dans le code — la calibration est faite, il reste à implémenter la permutation effective.

---

## Ce qui n'est pas encore assez précis

### Pose caméra FK — implémentée le 2026-05-14

**Contexte :** Frames 08, 09, 17 de la session 13_05_20h40 présentaient des `tz` aberrants (−1.5 à −9 cm vs nominal 1.243 m) à cause du head manager PAL qui ramène la tête à sa position de repos quelques centaines de ms après `set_head_tilt`.

**Solution implémentée :** `capture_rgbd_with_pose_fk()` dans `telecommande/capture_rgbd_pose.py`.

Deux apports concrets :
1. **Stabilisation active** : si `head_tilt_rad` est fourni, le script remote attend que `head_2_joint` soit à ± 0.02 rad de l'angle commandé ET stable pendant 100 ms avant de déclencher la capture. Timeout configurable (défaut 5 s).
2. **Décomposition explicite** : `T_map_cam = T_map_base @ T_base_cam` — les deux lookups TF sont séparés, rendant la dépendance sur la localisation laser (base) et la cinématique (articulations) explicite.

`RoomScanner.capture_and_integrate()` utilise maintenant `capture_rgbd_with_pose_fk` par défaut. L'angle commandé est passé automatiquement depuis `navigate_and_capture` et `navigate_and_capture_safe`. La capture REPL manuelle (`capture` sans navigation) ne fait pas d'attente de stabilité (`commanded_head_tilt_rad=None`).

Le `scan_log.json` contient maintenant deux champs supplémentaires par entrée :
- `head_joints` : `{'head_1': rad, 'head_2': rad}` — angles réels au moment de la capture
- `commanded_tilt_rad` : angle commandé (pour diff avec l'angle réel)
- `pose_source` : `'fk'` ou `'fallback_zero'`

**Format de retour :** superset de `capture_rgbd_with_pose` — `{translation, quaternion, rgb_path, depth_path, head_joints, pose_source}`. Entièrement compatible avec `RtabmapPoseWrapper.update_from_tf()` et `TSDFFusion.integrate()`.

---

### Synchronisation RGB-D + pose sous mouvement

`capture_rgbd_with_pose_fk` effectue deux souscriptions ROS séparées. Les expériences réelles ont toutes été faites robot à l'arrêt. **Décision retenue pour v1 :** imposer que TIAGo soit à l'arrêt complet avant chaque capture.

### Gestion des échecs de navigation

Si MoveBase échoue (obstacle, timeout, goal inaccessible). **Décision retenue pour v1 :** prendre le goal suivant dans la liste beam search (MAGICIAN en retourne plusieurs classés). Si tous invalides → logger et passer à l'itération suivante.

### Évaluation de couverture sans mesh de référence

`gt_scene.scene_coverage()` utilise un mesh GT inexistant en réel. **Décision retenue pour v1 :** désactiver cette métrique. Proxy optionnel : nombre de voxels TSDF occupés. Commentaire en place dans le code.

### Colored ICP — statut incertain (précision go_to à confirmer)

Les expériences réelles (paires ~5 cm de déplacement RTAB-Map) ont produit des corrections ICP de ~13–15 cm avec fitness 0.18–0.34. Interprété initialement comme une divergence. La calibration du 2026-05-13 n'a pas mesuré l'erreur go_to physique (étape optionnelle non effectuée). **Relancer `calibration_wizard.py` en incluant la mesure mètre-ruban** pour statuer définitivement.

### Imprécision de navigation MoveBase — impact sur MAGICIAN *(analysé 2026-05-14)*

#### Constat expérimental

La commande `go 1 1 0` produit une position réelle `where ≈ 0.859 0.927 -0.002`, soit ~14 cm d'erreur en X et ~7 cm en Y. Cette erreur est cohérente avec le paramètre `xy_goal_tolerance` de MoveBase (souvent 0.10–0.15 m par défaut sur TIAGo) — ce n'est pas une dégradation, c'est le comportement normal du planificateur.

#### Architecture MAGICIAN — ce qui est protégé

**MAGICIAN ne consomme jamais la position physique réelle du robot.** Dans [`magician_planning_tiago.py:433`](magician_planning_tiago.py#L433) :

```python
camera.update_camera(next_idx, ...)
```

`next_idx` est l'**index discret** choisi par le beam search. C'est cet index qui alimente `pose_history` ([`macarons_utils.py:4027`](../macarons/utility/macarons_utils.py#L4027)) et `cam_idx_history`. La position 3D stockée dans `X_cam` et `X_cam_history` est calculée depuis l'index canonique ([`macarons_utils.py:2147`](../macarons/utility/macarons_utils.py#L2147)) — jamais depuis la position réelle. Il y a donc **deux mondes entièrement décorrélés** :

| Monde | Ce qui est utilisé | Protégé ? |
|---|---|---|
| Planification MAGICIAN (indices, `pose_history`) | Index discret commandé | Oui — aucune imprécision |
| Reconstruction TSDF | Vraie pose RTAB-Map | Oui — découplage complet |
| Coverage model (SconeOcc/SconeVis) | Position canonique de la cellule | **Non — gap réel** |

Conséquences directes : pas de risque de confusion de cellule, pas d'accumulation d'erreur inter-étapes, pas de dérive de la grille.

#### Le vrai gap — coverage model vs capture réelle

Le modèle neuronal prédit le gain de couverture de la prochaine pose **en passant la position canonique de la cellule** comme entrée `X_cam`. Il a été entraîné avec des caméras placées exactement au centre de chaque cellule. En déploiement réel, la capture a lieu ~14 cm à côté.

Conséquence : le modèle prédit le gain de couverture depuis un point où le robot n'était pas. Deux sous-cas :

- **Erreur aléatoire (bruit centré)** : l'impact moyen est faible, les erreurs se compensent sur l'ensemble de la trajectoire.
- **Erreur systématique (biais directionnel)** : ex. MoveBase s'arrête toujours légèrement en retrait dans le sens de l'avance. Certaines zones sont capturées depuis un angle systématiquement décalé sans que le modèle l'apprenne. MAGICIAN croit avoir couvert des régions qu'il n'a pas réellement vues sous le bon angle.

**C'est la distinction critique à établir** : bruit ou biais. Elle détermine si l'impact sur la qualité de couverture est marginal ou structurel.

#### X_cam_history — trajectoire canonique, pas réelle

La boucle aux lignes [`magician_planning_tiago.py:241-243`](magician_planning_tiago.py#L241) reparcourt `camera.X_cam_history` pour les calculs de surface et de couverture. Toutes ces positions sont les centres canoniques de grille. Le proxy de couverture calculé par MAGICIAN est donc la couverture qu'*aurait donnée* une trajectoire parfaitement précise — pas la couverture réelle. Sur une longue trajectoire, ce décalage cumulé peut conduire à une sur-estimation de la couverture réellement atteinte.

#### Chiffres de référence (tiago_room)

- Pas de grille entre cellules adjacentes : ~60 cm (axe X/Z), ~71 cm (axe Y)
- Erreur MoveBase observée : ~14 cm en X, ~7 cm en Y
- Erreur relative : ~23 % d'un pas de grille → **le robot reste dans la bonne cellule**
- L'erreur ne crée pas de confusion de cellule mais introduit un biais dans l'estimation de couverture

#### Action requise

Mesurer l'erreur go_to sur N répétitions (ex. 10 `go 1 1 0` consécutifs) et analyser la distribution :
- Si l'erreur est centrée et de faible variance → impact marginal, aucune correction nécessaire.
- Si l'erreur est biaisée dans une direction cohérente → envisager une correction de l'offset dans `magician_bridge.py` (compensate à la source) ou pondérer la métrique de couverture MAGICIAN.

Voir aussi le point "Colored ICP" ci-dessus — une mesure mètre-ruban lors de la même session répondrait aux deux questions simultanément.

---

## Résumé de priorité (état actuel)

```
Fait :
  1. navigate_to(x, y, theta) → bool       — magician_bridge.py
  2. magician_goal_to_tiago(pose)            — magician_bridge.py + calibré 2026-05-13
  3. depth_conversion.py                    — png_depth_to_pt()
  5. magician_planning_tiago.py             — tsdf → fill_surface_scene
  FK. capture_rgbd_with_pose_fk()           — stabilisation tête + décomposition explicite pose (2026-05-14)

Prochain maillon :
  4. Remplacement de camera.capture_image(mesh) par la séquence réelle
     (navigate_to → capture_rgbd_with_pose_fk → tsdf.integrate → depth_to_pt)

Optionnel / investigation :
  6. Remplacer gt_scene coverage par une métrique proxy TSDF
  7. Remplacer line_segment_mesh_intersection par costmap/laser TIAGo
  8. Mesurer précision réelle go_to (N répétitions + mètre ruban)
     → statue sur ICP ET sur le biais coverage model (bruit vs biais directionnel)
  9. Analyser les head_joints dans scan_log.json pour quantifier le drift résiduel
     (comparer commanded_tilt_rad vs head_joints.head_2 sur N captures)
```
