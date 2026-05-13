# Intégration TIAGo — État des lieux et feuille de route

| | |
|---|---|
| **Créé le** | 2026-05-08 |
| **Dernière modification** | 2026-05-13 |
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

Ce dépôt contient l'ensemble des outils Python développés pour **piloter le robot TIAGo** (PAL Robotics) depuis un PC distant. TIAGo est un robot mobile à bras manipulateur équipé d'une caméra RGB-D (surement Orbbec Astra S) et tournant sous **ROS1 Noetic**.

Il se compose de :
- **`TiagoClient`** — connexion SSH/SFTP au robot, exécution de scripts ROS à distance.
- **`MovementController`** — commandes de vitesse sur la base mobile (`cmd_vel`).
- **`CameraInterface`** — capture d'images RGB et RGB-D, téléchargement sur le PC.
- **`capture_rgbd_with_pose`** — capture RGB-D **avec** la pose caméra simultanée lue depuis l'arbre TF ROS (`map → xtion_depth_optical_frame`).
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

### Maillon 1 — `navigate_to(x, y, theta) → bool` *(à faire)*

**Problème :** `aller_a.py` est un script exécuté en ligne de commande. La boucle MAGICIAN a besoin d'une fonction Python appelable qui envoie un goal MoveBase, bloque jusqu'à l'arrivée du robot (ou un timeout), et retourne `True`/`False`.

**Ce qu'il faut écrire :** un wrapper Python autour de l'action MoveBase ROS, exécuté via `TiagoClient.execute_command()` ou intégré directement dans un nœud ROS tournant sur le robot. Le code de `aller_a.py` contient déjà la logique complète (`actionlib.SimpleActionClient`, `wait_for_result`, lecture du `GoalStatus`) — il faut l'encapsuler en fonction appelable.

---

### Maillon 2 — Conversion goal MAGICIAN → commande TIAGo *(architecture décidée)*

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
> Choix v1 : ignorer Y de MAGICIAN (hauteur physique TIAGo fixe ~1.2 m). À mesurer précisément via `tf echo /map /xtion_depth_optical_frame` (composante z quand le robot est sur sol plat, tête en position neutre). Cette valeur servira à initialiser `Y_init = hauteur_m × scene_scale_factor` dans le `settings.json` de la salle réelle.

**Q5 — Offset caméra-base**
> La caméra n'est pas au centre de la base. À mesurer via `tf echo /base_footprint /xtion_depth_optical_frame` (composantes x et y). Correction : `X_base = X_cam − R(θ) × offset_xy`.

**Q — Base seule vs base + tête**
> Choix v1 (Option A) : la base pointe toujours dans la direction de l'azimut (`θ_base = f(azim)`). La tête fait uniquement le tilt (`head_2_joint = f(elev)`). `head_1_joint = 0`. Simple, mais chaque changement de direction implique une rotation de la base. Option B (future) : base fixe, tête compense en pan et tilt, limité par le débattement ~±90°.

#### Formule de conversion (structure — constantes à compléter après mesures)

```python
# pose = [X, Y, Z, elev_deg, azim_deg] en unités internes MAGICIAN
s = scene_scale_factor  # = 10.0

# Cas : MAGICIAN z ↔ ROS x (à confirmer par calibration)
x_ros   = Z / s
y_ros   = X / s
theta   = deg2rad(azim_deg)

# Cas : MAGICIAN z ↔ ROS y (alternative)
x_ros   = X / s
y_ros   = Z / s
theta   = deg2rad(90 - azim_deg)

# Tête (indépendant de la calibration)
head_tilt = deg2rad(elev_deg)   # head_2_joint — signe à vérifier sur le robot
head_pan  = 0.0                 # head_1_joint

# Correction offset caméra-base (valeurs à mesurer)
# x_ros -= cos(theta) * offset_x - sin(theta) * offset_y
# y_ros -= sin(theta) * offset_x + cos(theta) * offset_y
```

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

**TODO restant :** appliquer la permutation d'axes ROS→MAGICIAN après la calibration physique. Commentaire en place dans le code.

---

## Ce qui n'est pas encore assez précis

### Synchronisation RGB-D + pose sous mouvement

`capture_rgbd_with_pose` effectue deux souscriptions ROS séparées. Les expériences réelles ont toutes été faites robot à l'arrêt. **Décision retenue pour v1 :** imposer que TIAGo soit à l'arrêt complet avant chaque capture.

### Gestion des échecs de navigation

Si MoveBase échoue (obstacle, timeout, goal inaccessible). **Décision retenue pour v1 :** prendre le goal suivant dans la liste beam search (MAGICIAN en retourne plusieurs classés). Si tous invalides → logger et passer à l'itération suivante.

### Évaluation de couverture sans mesh de référence

`gt_scene.scene_coverage()` utilise un mesh GT inexistant en réel. **Décision retenue pour v1 :** désactiver cette métrique. Proxy optionnel : nombre de voxels TSDF occupés. Commentaire en place dans le code.

### Colored ICP — statut incertain (précision go_to à confirmer)

Les expériences réelles (paires ~5 cm de déplacement RTAB-Map) ont produit des corrections ICP de ~13–15 cm avec fitness 0.18–0.34. Interprété initialement comme une divergence. La calibration du 2026-05-13 n'a pas mesuré l'erreur go_to physique (étape optionnelle non effectuée). **Relancer `calibration_wizard.py` en incluant la mesure mètre-ruban** pour statuer définitivement.

---

## Résumé de priorité (état actuel)

```
Fait :
  1. navigate_to(x, y, theta) → bool       — magician_bridge.py
  2. magician_goal_to_tiago(pose)            — magician_bridge.py + calibré 2026-05-13
  3. depth_conversion.py                    — png_depth_to_pt()
  5. magician_planning_tiago.py             — tsdf → fill_surface_scene

Prochain maillon :
  4. Remplacement de camera.capture_image(mesh) par la séquence réelle
     (navigate_to → capture_rgbd_with_pose → tsdf.integrate → depth_to_pt)

Optionnel :
  6. Remplacer gt_scene coverage par une métrique proxy TSDF
  7. Remplacer line_segment_mesh_intersection par costmap/laser TIAGo
  8. Mesurer précision réelle go_to (mètre ruban) pour statuer sur ICP
```
