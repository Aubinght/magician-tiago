# Conventions MAGICIAN et correspondance avec ROS / TIAGo

| | |
|---|---|
| **Créé le** | 2026-05-08 |
| **Dernière modification** | 2026-05-08 |
| **Auteur** | Aubin |

---

## Avancement

| Sujet | État |
|---|---|
| Alignement des origines (Q1) | Décidé |
| Facteur d'échelle et nature de V_cam (Q2) | Décidé |
| Formule azimut → θ_base (Q3) | Décidé (dépend de la calibration Q1) |
| Hauteur caméra (Q4) | À mesurer sur le robot |
| Offset caméra-base (Q5) | À mesurer sur le robot |
| Décomposition base vs tête | Décidé (Option A, v1) |
| Calibration axe horizontal MAGICIAN ↔ ROS | À mesurer sur le robot |

---

## Système de coordonnées

### MAGICIAN — convention y-up (PyTorch3D)

| Axe | Rôle |
|---|---|
| x | horizontal |
| y | **vertical (haut)** |
| z | horizontal |

### ROS map frame — convention z-up

| Axe | Rôle |
|---|---|
| x | avant du robot |
| y | gauche du robot |
| z | **vertical (haut)** |

> La frame caméra optique (`xtion_depth_optical_frame`) suit une convention différente : z = avant de la caméra, x = droite, y = bas.

### Correspondance MAGICIAN → ROS map

| MAGICIAN | ROS map | Remarque |
|---|---|---|
| `X_cam[0]` (x) | `x` ou `y` | à calibrer empiriquement (voir Q1) |
| `X_cam[1]` (y) | `z` (hauteur) | ignoré pour la navigation base |
| `X_cam[2]` (z) | `y` ou `x` | l'autre axe horizontal |
| azimut (degrés) | yaw θ (radians) | formule dépend de la calibration — voir Q3 |
| élévation (degrés) | `head_2_joint` (tilt) | correspondance directe, signe à vérifier |

---

## Représentation d'un goal MAGICIAN

MAGICIAN produit une pose caméra sous la forme d'un tenseur 5D :

```
pose = [X, Y, Z, elev_deg, azim_deg]
```

| Composante | Type | Plage (config fushimi) | Signification |
|---|---|---|---|
| `X` | position | continu | coordonnée horizontale 1 — unités internes |
| `Y` | position | continu | hauteur — unités internes |
| `Z` | position | continu | coordonnée horizontale 2 — unités internes |
| `elev_deg` | angle | [-60°, +60°] | élévation du regard |
| `azim_deg` | angle | [0°, 324°] | azimut du regard |

**`V_cam` n'est pas un vecteur 3D** — c'est le couple `(élévation, azimut)` en degrés.

---

## Facteur d'échelle

`scene_scale_factor = 10.0` (défini dans les configs d'entraînement MACARONS).

Toutes les coordonnées MAGICIAN internes sont dans les unités du mesh OBJ **multipliées par 10**.

```
X_physique = X_cam_magician / scene_scale_factor
```

Les valeurs dans `settings.json` (`x_min`, `x_max`) sont dans l'unité native du mesh OBJ. Elles sont multipliées par `scene_scale_factor` au chargement (`SceneSettings.__init__`, `CameraSettings.__init__`).

---

## Convention de l'azimut MAGICIAN

Tracé depuis `get_camera_RT` → `get_cartesian_coords` :

```
ray = [cos(elev)*sin(azim), sin(elev), cos(elev)*cos(azim)]
```

Pour `elev = 0` (regard horizontal) :

| azim MAGICIAN | Direction du regard (x, y, z MAGICIAN) |
|---|---|
| 0° | (0, 0, **+1**) → vers **+z** MAGICIAN |
| 90° | (**+1**, 0, 0) → vers **+x** MAGICIAN |
| 180° | (0, 0, **-1**) → vers **-z** MAGICIAN |
| 270° | (**-1**, 0, 0) → vers **-x** MAGICIAN |

**azim = 0 correspond au regard vers +z MAGICIAN, pas vers +x.**

---

## Alignement des origines (Q1 — décidé)

- L'origine du frame `map` de TIAGo au démarrage de la session = origine de l'espace scène MAGICIAN.
- Les axes sont supposés parallèles (pas de rotation fixe entre les deux repères).
- La correspondance exacte MAGICIAN x/z ↔ ROS x/y est déterminée par une calibration physique unique (voir questions en suspens).

---

## Décomposition du goal 3D pour TIAGo (Option A — v1)

MAGICIAN ne connaît pas la distinction base/tête. La décomposition est notre choix d'architecture.

**Option A retenue pour v1 :** la base pointe toujours dans la direction de l'azimut. La tête fait uniquement le tilt.

| Composante MAGICIAN | → Navigation base | → Tête |
|---|---|---|
| `X`, `Z` (plan horizontal) | `(x_ros, y_ros)` envoyé à MoveBase | — |
| `Y` (hauteur) | ignoré (hauteur caméra physique fixe) | — |
| `azim_deg` | `θ_base` (yaw, formule dépend calibration) | `head_1_joint = 0` |
| `elev_deg` | — | `head_2_joint` (tilt) |

**Option B (future) :** la base navigue sans se réorienter, la tête compense en pan et tilt. Limité par le débattement physique de `head_1_joint` (~±90°).

---

## Formule de conversion résumée

```python
# pose = [X, Y, Z, elev_deg, azim_deg] en unités internes MAGICIAN
s = scene_scale_factor  # = 10.0

# Cas : MAGICIAN z ↔ ROS x  (à confirmer par calibration)
x_ros   = Z / s
y_ros   = X / s
theta   = deg2rad(azim_deg)        # azim=0 → +z MAGICIAN → +x ROS → theta=0

# Cas : MAGICIAN z ↔ ROS y  (alternative)
x_ros   = X / s
y_ros   = Z / s
theta   = deg2rad(90 - azim_deg)

# Tête (indépendant de la calibration)
head_tilt = deg2rad(elev_deg)      # head_2_joint — signe à vérifier sur le robot
head_pan  = 0.0                    # head_1_joint
```

La formule azimut→theta et la formule de position sont **liées** : une seule calibration physique les règle toutes les deux.

---

## Questions en suspens

### Calibration axe horizontal MAGICIAN ↔ ROS

**Question :** MAGICIAN x ↔ ROS x, ou MAGICIAN z ↔ ROS x ?

**Solution :** déplacer TIAGo de +1 m en x ROS (via `aller_a.py`), lire la pose caméra RTAB-Map, observer quel composant de la position MAGICIAN augmente. Mesure unique sur le robot réel, règle aussi la formule azimut→theta.

---

### Q4 — Hauteur de la caméra au-dessus du sol

**Question :** quelle est la hauteur exacte (en mètres) de `xtion_depth_optical_frame` au-dessus du sol quand TIAGo est sur surface plate, tête en position standard ? Cette valeur fixe le `Y` de départ dans l'espace MAGICIAN (`Y_init = hauteur × scene_scale_factor`).

**Solution :** script dans le repo TIAGo Controller :
```
tf echo /map /xtion_depth_optical_frame
```
Lire le composant z quand le robot est sur sol plat, tête en position neutre.

---

### Q5 — Offset caméra-base dans le plan horizontal

**Question :** de combien la caméra est-elle décalée par rapport au centre de la base (`base_footprint`) dans le plan (x, y) ? Cet offset est nécessaire pour que la base navigue vers la bonne position (X_base = X_cam − R(θ) × offset).

**Solution :** script dans le repo TIAGo Controller :
```
tf echo /base_footprint /xtion_depth_optical_frame
```
Lire les composantes x et y.

---

### Signe de `head_2_joint` pour l'élévation

**Question :** élévation positive dans MAGICIAN (regard vers le haut) correspond-il à `head_2_joint` positif ou négatif ?

**Solution :** commande manuelle sur le robot : envoyer `head_2_joint = +0.3 rad`, observer si la tête monte ou descend.
