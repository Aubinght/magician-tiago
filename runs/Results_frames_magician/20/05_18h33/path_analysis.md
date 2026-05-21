# Analyse du chemin TIAGo — Run 20/05/2026 18h33

## Conventions

| Paramètre | Valeur |
|---|---|
| Axe convention | ZX : `x_ros = Z_mag / 10`, `y_ros = X_mag / 10` |
| θ_robot (depuis FK) | `yaw_caméra + 90°` (caméra xtion montée à -90° autour Z) |
| Grille caméra | 5 (X) × 2 (Y_mag) × 10 (Z) = 100 positions |
| Angles | 5 élév × 8 azim → 4 000 poses totales |
| HEAD_TILT_SIGN | -1 : elev_deg>0 → tête bas → head2 négatif |

**Grille X_idx → y_ros (m) :** -3.005, -1.915, -0.825, +0.265, +1.355  
**Grille Z_idx → x_ros (m) :** -4.085, -3.155, -2.225, -1.295, -0.365, +0.565, +1.495, +2.425, +3.355, +4.285  
**Azimuth idx → degrés :** 0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°

**Pièce totale :** 6.4 m × 10.3 m  
**Départ :** idx=[3,0,4,2,0], x_ros=-0.365, y_ros=+0.265, θ=0°

---

## Sources de données

| Frames | Source | Info disponible |
|---|---|---|
| 0–1 | scan_log.json (idx 0–1) | FK position uniquement |
| 2–50 | log.md | MAGICIAN idx + FK complets |
| 51–74 | scan_log.json (idx 50–71) | FK position + θ inféré uniquement |
| 75–90 | terminal.txt | MAGICIAN idx + FK complets |
| 91 | terminal.txt | MANUEL (voir fin de run) |

**Fichiers .pt manquants (poses skippées, user [s]) :** 48, 53, 55, 73, 76, 82, 84

---

## Tableau complet des frames

### Frames 0–50 (log.md)

| frame | idx MAGICIAN [X,Y,Z,elev,azim] | ROS goal (x, y, θ) | tilt | FK réel (x, y, z) |
|---|---|---|---|---|
| 0–1 | [3,0,4,2,0] start | x=-0.37, y=+0.27, θ=0° | 0° | (FK scan_log[0–1]) |
| 2 | [2,0,3,2,0] | x=-1.48, y=-0.93, θ=0° | 0° | (-1.181, -0.886, 1.392) |
| 3 | [1,0,3,2,0] | x=-1.48, y=-2.02, θ=0° | 0° | (-1.273, -1.863, 1.393) |
| 4 | [0,0,3,2,0] | x=-1.48, y=-3.11, θ=0° | 0° | (-1.312, -2.948, 1.393) |
| 5 | [0,0,2,2,0] | x=-2.41, y=-3.11, θ=0° | 0° | (-2.167, -2.966, 1.392) |
| 6 | [0,0,1,2,0] | x=-3.34, y=-3.11, θ=0° | 0° | (-3.086, -2.978, 1.393) |
| 7 | [0,0,0,2,0] | x=-4.27, y=-3.11, θ=0° | 0° | (-4.017, -3.001, 1.392) |
| 8 | [0,0,0,1,0] | x=-4.27, y=-3.11, θ=0° | +30°↑ | (-4.070, -3.001, 1.430) |
| 9 | [0,0,0,0,0] | x=-4.27, y=-3.11, θ=0° | +45°↑ | (-4.093, -3.002, 1.435) |
| 10 | [0,0,0,0,1] | x=-4.14, y=-3.21, θ=45° | +45°↑ | (-4.121, -3.004, 1.435) |
| 11 | [0,0,0,1,1] | x=-4.14, y=-3.21, θ=45° | +30°↑ | (-4.106, -2.987, 1.429) |
| 12 | [0,0,1,1,1] | x=-3.21, y=-3.21, θ=45° | +30°↑ | (-3.218, -3.063, 1.430) |
| 13 | [1,0,1,1,1] | x=-3.21, y=-2.12, θ=45° | +30°↑ | (-3.192, -2.013, 1.429) |
| 14 | [1,0,2,1,1] | x=-2.28, y=-2.12, θ=45° | +30°↑ | (-2.304, -1.972, 1.429) |
| 15 | [1,0,3,1,1] | x=-1.35, y=-2.12, θ=45° | +30°↑ | (-1.382, -1.967, 1.430) |
| 16 | [1,0,3,2,1] | x=-1.35, y=-2.12, θ=45° | 0° | (-1.346, -1.927, 1.394) |
| 17 | [2,0,3,2,1] | x=-1.35, y=-1.03, θ=45° | 0° | (-1.305, -0.870, 1.392) |
| 18 | [2,1,3,2,1] | x=-1.35, y=-1.03, θ=45° | 0° | (-1.305, -0.870, 1.393) |
| 19 | [2,1,4,2,1] | x=-0.42, y=-1.03, θ=45° | 0° | (-0.410, -0.842, 1.392) |
| 20 | [2,1,4,2,2] | x=-0.26, y=-1.01, θ=90° | 0° | (-0.387, -0.775, 1.393) |
| 21 | [2,0,4,2,2] | x=-0.26, y=-1.01, θ=90° | 0° | (-0.386, -0.775, 1.393) |
| 22 | [1,0,4,2,2] | x=-0.26, y=-2.10, θ=90° | 0° | (-0.410, -1.865, 1.392) |
| 23 | [1,1,4,2,2] | x=-0.26, y=-2.10, θ=90° | 0° | (-0.407, -1.866, 1.393) |
| 24 | *(log tronqué)* | x≈-0.44, y≈-2.10, θ≈135° | 0° | (-0.443, -1.856, 1.392) |
| 25 | *(log tronqué)* | x≈+0.50, y≈-2.10, θ≈135° | 0° | (+0.499, -1.875, 1.392) |
| 26 | *(log tronqué)* | x≈+0.50, y≈-2.10, θ≈135° | 0° | (+0.500, -1.875, 1.392) |
| 27 | *(log tronqué)* | x≈+0.54, y≈-1.03, θ≈135° | 0° | (+0.537, -0.861, 1.393) |
| 28 | *(log tronqué)* | x≈+0.69, y≈-1.01, θ≈0° | 0° | (+0.690, -0.734, 1.392) |
| 29 | *(log tronqué)* | x≈+0.69, y≈-1.01, θ≈0° | 0° | (+0.689, -0.733, 1.392) |
| 30 | [2,1,5,2,3] | x=+0.77, y=-0.88, θ=135° | 0° | (+0.535, -0.861, 1.392) |
| 31 | [2,1,6,2,3] | x=+1.70, y=-0.88, θ=135° | 0° | (+1.426, -0.819, 1.392) |
| 32 | [3,1,6,2,3] | x=+1.70, y=+0.21, θ=135° | 0° | (+1.475, +0.214, 1.393) |
| 33 | [3,0,6,2,3] | x=+1.70, y=+0.21, θ=135° | 0° | (+1.476, +0.214, 1.392) |
| 34 | [2,0,6,2,3] | x=+1.70, y=-0.88, θ=135° | 0° | (+1.462, -0.686, 1.393) |
| 35 | [2,0,7,2,3] | x=+2.63, y=-0.88, θ=135° | 0° | (+2.335, -0.741, 1.392) |
| 36 | [2,1,7,2,3] | x=+2.63, y=-0.88, θ=135° | 0° | (+2.333, -0.741, 1.393) |
| 37 | [2,1,7,2,2] | x=+2.53, y=-1.01, θ=90° | 0° | (+2.406, -0.708, 1.393) |
| 38 | [2,0,7,2,2] | x=+2.53, y=-1.01, θ=90° | 0° | (+2.406, -0.708, 1.393) |
| 39 | [2,0,6,2,2] | x=+1.60, y=-1.01, θ=90° | 0° | (+1.598, -0.719, 1.392) |
| 40 | [2,0,6,3,2] | x=+1.60, y=-1.01, θ=90° | -30°↓ | (+1.600, -0.694, 1.335) |
| 41 | [2,0,5,3,2] | x=+0.67, y=-1.01, θ=90° | -30°↓ | (+0.650, -0.680, 1.335) |
| 42 | [2,0,4,3,2] | x=-0.26, y=-1.01, θ=90° | -30°↓ | (-0.269, -0.678, 1.336) |
| 43 | [2,0,3,3,2] | x=-1.19, y=-1.01, θ=90° | -30°↓ | (-1.187, -0.730, 1.336) |
| 44 | [2,0,3,2,2] | x=-1.19, y=-1.01, θ=90° | 0° | (-1.190, -0.756, 1.392) |
| 45 | [2,1,3,2,2] | x=-1.19, y=-1.01, θ=90° | 0° | (-1.188, -0.755, 1.392) |
| 46 | [2,1,2,2,2] | x=-2.12, y=-1.01, θ=90° | 0° | (-2.104, -0.759, 1.393) |
| 47 | [2,0,2,2,2] | x=-2.12, y=-1.01, θ=90° | 0° | (-2.105, -0.759, 1.393) |
| 48 | **SKIP** [2,0,1,2,2] | x=-3.05, y=-1.01, θ=90° | — | — |
| 49 | [2,0,2,1,2] | x=-2.12, y=-1.01, θ=90° | +30°↑ | (-2.106, -0.810, 1.429) |
| 50 | [2,1,2,1,2] | x=-2.12, y=-1.01, θ=90° | +30°↑ | (-2.108, -0.811, 1.429) |

---

### Frames 51–74 — FK uniquement (MAGICIAN idx non logué)

> θ inféré via `θ_robot ≈ yaw_caméra + 90°`.  
> tilt : `+30°↑` = head2>0 (elev_deg=-30 MAGICIAN), `-30°↓` = head2<0 (elev_deg=+30 MAGICIAN).

| frame | FK (x, y, z) | θ inféré | tilt | X/Z grid approx |
|---|---|---|---|---|
| 51 | (-3.166, -0.913, 1.430) | ≈90° | +30°↑ | X_idx=2, Z_idx=1 |
| 52 | (-3.169, -0.862, 1.394) | ≈90° | 0° | X_idx=2, Z_idx=1 |
| 53 | **SKIP** | — | — | — |
| 54 | (-3.211, -0.856, 1.393) | ≈135° | 0° | X_idx=2, Z_idx=1 |
| 55 | **SKIP** | — | — | — |
| 56 | (-2.293, -0.837, 1.392) | ≈135° | 0° | X_idx=2, Z_idx=2 |
| 57 | (-1.345, -0.839, 1.393) | ≈135° | 0° | X_idx=2, Z_idx=3 |
| 58 | (-0.397, -0.843, 1.393) | ≈135° | 0° | X_idx=2, Z_idx=4 |
| 59 | (-0.398, -0.844, 1.393) | ≈135° | 0° | X_idx=2, Z_idx=4 ← doublon Y_mag |
| 60 | (-1.228, -0.821, 1.392) | ≈135° | 0° | X_idx=2, Z_idx=3 |
| 61 | (-1.281, -1.779, 1.393) | ≈135° | 0° | X_idx=1, Z_idx=3 |
| 62 | (-0.437, -1.869, 1.393) | ≈135° | 0° | X_idx=1, Z_idx=4 |
| 63 | (-0.458, -1.851, 1.336) | ≈135° | -30°↓ | X_idx=1, Z_idx=4 |
| 64 | (+0.478, -1.870, 1.336) | ≈135° | -30°↓ | X_idx=1, Z_idx=5 |
| 65 | (+0.492, -0.838, 1.336) | ≈135° | -30°↓ | X_idx=2, Z_idx=5 |
| 66 | (-0.331, -0.810, 1.336) | ≈135° | -30°↓ | X_idx=2, Z_idx=4 |
| 67 | (-1.253, -0.812, 1.336) | ≈135° | -30°↓ | X_idx=2, Z_idx=3 |
| 68 | (-2.184, -0.807, 1.336) | ≈135° | -30°↓ | X_idx=2, Z_idx=2 |
| 69 | (-2.222, -1.761, 1.336) | ≈135° | -30°↓ | X_idx=1, Z_idx=2 |
| 70 | (-2.203, -1.777, 1.393) | ≈135° | 0° | X_idx=1, Z_idx=2 |
| 71 | (-3.065, -1.832, 1.393) | ≈135° | 0° | X_idx=1, Z_idx=1 |
| 72 | (-3.082, -1.813, 1.336) | ≈135° | -30°↓ | X_idx=1, Z_idx=1 |
| 73 | **SKIP** | — | — | — |
| 74 | (-3.133, -0.836, 1.336) | ≈135° | -30°↓ | X_idx=2, Z_idx=1 |

---

### Frames 75–91 (terminal.txt)

| frame | idx MAGICIAN [X,Y,Z,elev,azim] | ROS goal (x, y, θ) | tilt | FK réel (x, y, z) |
|---|---|---|---|---|
| 75 | [2,1,1,3,2] | x=-3.05, y=-1.01, θ=90° | -30°↓ | (-3.035, -0.720, 1.336) |
| 76 | **SKIP** [2,1,0,3,2] | x=-3.98, y=-1.01, θ=90° | — | — |
| 77 | [2,1,2,3,2] | x=-2.12, y=-1.01, θ=90° | -30°↓ | (-2.272, -0.768, 1.336) |
| 78 | [2,0,2,3,2] | x=-2.12, y=-1.01, θ=90° | -30°↓ | (-2.271, -0.767, 1.336) |
| 79 | [2,0,2,3,1] | x=-2.28, y=-1.03, θ=45° | -30°↓ | (-2.067, -0.783, 1.336) |
| 80 | [2,0,2,2,1] | x=-2.28, y=-1.03, θ=45° | 0° | (-2.087, -0.802, 1.393) |
| 81 | [3,0,2,2,1] | x=-2.28, y=+0.06, θ=45° | 0° | (-2.157, +0.195, 1.393) |
| 82 | **SKIP** [3,0,1,2,1] | x=-3.21, y=+0.06, θ=45° | — | — |
| 83 | [3,1,2,2,1] | x=-2.28, y=+0.06, θ=45° | 0° | (-2.156, +0.196, 1.393) |
| 84 | **SKIP** [3,1,1,2,1] | x=-3.21, y=+0.06, θ=45° | — | — |
| 85 | [4,1,2,2,1] | x=-2.28, y=+1.15, θ=45° | 0° | (-2.116, +1.275, 1.393) |
| 86 | [4,0,2,2,1] | x=-2.28, y=+1.15, θ=45° | 0° | (-2.117, +1.275, 1.393) |
| 87 | [4,0,2,2,0] | x=-2.41, y=+1.25, θ=0° | 0° | (-2.111, +1.263, 1.393) |
| 88 | [3,0,2,2,0] | x=-2.41, y=+0.16, θ=0° | 0° | (-2.183, +0.331, 1.393) |
| 89 | [3,1,2,2,0] | x=-2.41, y=+0.16, θ=0° | 0° | (-2.183, +0.332, 1.393) |
| 90 | [4,1,2,2,0] | x=-2.41, y=+1.25, θ=0° | 0° | (-2.190, +1.223, 1.393) |
| 91 | **MANUEL** | x=-2.00, y=-2.00, θ=0° | 0° | (-1.849, -1.873, 1.393) |

---

## Fin de run — frame 91 (MANUEL)

```
MAGICIAN n'a plus de poses accessibles depuis la position courante.
  → dernière proposition : [4,1,2,2,7] = x=-2.43, y=+1.41, θ=315°
[MANUAL] Navigation → x=-2.00 m  y=-2.00 m  θ=0.0°
[MANUAL] Pose MAGICIAN la plus proche : idx=0  (dist inf u.)
```

MAGICIAN avait saturé les poses du cluster X_idx=2–4, Z_idx=2 (zone x≈-2.2 m, y=0→+1.3 m).
L'utilisateur a navigué manuellement vers le centre-bas pour une dernière capture.

---

## Phases du trajet résumées

| Phase | Frames | Zone ROS | Comportement |
|---|---|---|---|
| **1** | 2–7 | x:-4.3→-1.5, y:-3.1, θ=0° | Descente vers coin SW, mur latéral |
| **2** | 8–11 | x:-4.3, y:-3.1→-3.2, θ=0°→45° | Saturation coin SW, tilts +30°/+45° |
| **3** | 12–16 | x:-3.2→-1.4, y:-3.2→-2.1, θ=45° | Remontée diagonale, tilt +30° |
| **4** | 17–23 | x:-1.3→-0.3, y:-1.0→-2.1, θ=45°→90° | Centre-droit, passage θ=90° |
| **5** | 24–29 | x:-0.4→+0.7, y:-2.1→-0.7, θ=135°→0° | *(log tronqué)* transition vers x+ |
| **6** | 30–36 | x:+0.8→+2.6, y:-0.9→+0.2, θ=135° | Moitié positive, extrémité nord |
| **7** | 37–50 | x:+2.5→-2.1, y:-1.0, θ=90° | Balayage θ=90°, tilts variés |
| **8** | 51–75 | x:-3.2→-0.4, y:-1.8→-0.7, θ=90°→135° | *(FK seulement)* retour θ=135° |
| **9** | 76–90 | x:-2.3→-2.1, y:-1.0→+1.3, θ=45°→0° | Cluster Z_idx=2, X_idx=2→4, côté +y |
| **10** | 91 | x:-1.85, y:-1.87 | MANUEL — MAGICIAN épuisé |

---

## Couverture mesurée (from log)

| Après frame | Coverage |
|---|---|
| 5 | 6% |
| 10 | 11% |
| 15 | 16% |
| 20 | 21% |
| 30 | 31% |
| 35 | 36% |
| 40 | 41% |
| 45 | 46% |
| 50 | 50% |

---

## Méthode de reconstruction

### Trois sources croisées

```
log.md          → frames 2–50   : MAGICIAN idx + ROS goal + FK_OK dans le texte
terminal.txt    → frames 75–91  : idem (log.md était tronqué à 2071 lignes)
scan_log.json   → frames 0–85   : FK position + quaternion pour TOUTES les captures
                                  (indice séquentiel ≠ numéro de frame à cause des skips)
```

### Mapping scan_log → numéro de frame

Le scan_log est écrit séquentiellement par `integrate_capture()`. Les poses skippées
(user [s]) ne déclenchent **pas** de capture : pas d'entrée scan_log, pas de .pt.

Conséquence : après chaque skip, l'indice scan_log est décalé d'1 par rapport au
numéro de frame .pt.

**Ancrage empirique** : on sait que `scan_log[20]` = frame_0020 (FK vérifié avec log.md).
On repère ensuite les skips dans la liste des .pt manquants :

```bash
ls frame_*.pt | sort -V | awk -F'frame_' '{print $2}' | sed 's/.pt//' | \
  awk 'BEGIN{prev=-1} {n=int($1); if(n!=prev+1) print "MANQUANT: "prev+1; prev=n}'
# → gaps à 48, 53, 55, 73, 76, 82, 84
```

Puis ancrage terminal.txt : `frame 75 FK_OK: -3.035 -0.720` → chercher cette valeur
dans scan_log → trouvé à index 72 → confirme le décalage cumulatif à ce point.

### Angle θ depuis le quaternion FK

Le scan_log stocke la pose de la **caméra** (T_map_cam), pas du robot.
La caméra xtion est montée avec une rotation de -90° autour de Z par rapport au châssis.

Empiriquement vérifié sur les frames à θ connu (log.md) :

```
θ_robot ≈ yaw_caméra + 90°

où yaw_caméra = atan2(2*(qw*qz + qx*qy), 1 - 2*(qy² + qz²))
```

Vérification :
- frame 2  (θ=0°)  → yaw_cam ≈ -93° → θ = -93+90 = -3° ≈ 0° ✓
- frame 20 (θ=90°) → yaw_cam ≈ +2°  → θ = 2+90 = 92° ≈ 90° ✓
- frame 30 (θ=135°)→ yaw_cam ≈ +47° → θ = 47+90 = 137° ≈ 135° ✓

### Inférence MAGICIAN idx depuis FK (frames 51–74)

Pour chaque frame, on calcule l'indice de grille le plus proche :

```python
X_grid = [-3.005, -1.915, -0.825, +0.265, +1.355]   # y_ros = X_mag/10
Z_grid = [-4.085, -3.155, -2.225, -1.295, -0.365,
          +0.565, +1.495, +2.425, +3.355, +4.285]   # x_ros = Z_mag/10
azim_grid = [0, 45, 90, 135, 180, 225, 270, 315]

X_idx = argmin |y_ros - X_grid[i]|
Z_idx = argmin |x_ros - Z_grid[i]|
azim_idx = argmin |(θ_robot % 360) - azim_grid[i]|
```

Pour le tilt :
- `head_joints['head_2']` ≈ `commanded_tilt_rad` (le joint suit la commande à ±0.02 rad)
- `commanded_tilt_rad > 0` → elev_deg < 0 (MAGICIAN regarde vers le bas) → `elev_idx ∈ {0,1}`
- `commanded_tilt_rad < 0` → elev_deg > 0 (MAGICIAN regarde vers le haut) → `elev_idx ∈ {3,4}`
- `commanded_tilt_rad ≈ 0` → elev_deg = 0 → `elev_idx = 2`

Pour Y_idx (hauteur caméra) :
- `z_fk ≈ 1.39` → Y_idx=0 (h=1.293 m)
- `z_fk ≈ 1.43` → Y_idx=1 (h=1.493 m)

### Couverture

Valeur `current coverage` extraite directement des lignes `=====current coverage: X.XX`
présentes tous les 5 frames dans log.md.

---

## Notes qualité

- **Drift AMCL** : écart goal/FK typiquement 0.1–0.3 m, cohérent avec ~3–7 cm/déplacement documenté.
- **Timeout stabilisation tête** : frames 9, 10 (`FK: timeout stabilisation tete`) — position capturée quand même.
- **Doublon Y_mag** : plusieurs paires de frames à position quasi-identique (Y_idx 0 et 1 = ±10 cm en hauteur caméra) : frames 17/18, 20/21, 22/23, 32/33, 37/38, 44/45, 46/47, 49/50…
- **Bug beam search pose dupliquée** : corrigé avant ce run (commit précédent).
- **zbuf** dans les .pt : profondeur en unités MAGICIAN (1 u. = 10 cm), shape [1,480,640,1], pixels invalides = -1.0.
