# Checklist pré-lancement MAGICIAN — nouvelle pièce

---

## 1. Mesures physiques

| À mesurer | Variable | Comment |
|-----------|----------|---------|
| **Longueur de la pièce** (axe Z_mag) | `ROOM_LENGTH_M` | Mètre ruban, mur→mur |
| **Largeur de la pièce** (axe X_mag) | `ROOM_WIDTH_M` | Mètre ruban, mur→mur |
| **Hauteur de la pièce** | `ROOM_HEIGHT_M` | Plafond au sol (défaut 2.5 m) |
| **Distance TIAGo → mur gauche** | `TIAGO_FROM_LEFT_M` | Depuis la position initiale (ROS 0,0) |
| **Distance TIAGo → mur derrière** | `TIAGO_FROM_BACK_M` | Depuis la position initiale (ROS 0,0) |

> **Convention :** TIAGo est à l'origine ROS (0, 0).
> "gauche" = sens X_mag positif, "derrière" = sens Z_mag négatif.

---

## 2. Mesure de la hauteur de caméra

Depuis la machine Linux, lancer `tiago_ros_shell` :

```bash
python tiago_commandes/tiago_ros_shell.py --host 10.68.0.1
```

Dans le shell interactif, utiliser la commande `run` :

```
> run bash -c 'source /opt/pal/gallium/setup.bash && rosrun tf tf_echo /base_footprint /xtion_depth_optical_frame'
```

Lire la composante **z** de la translation dans la sortie :

```
At time 0.000
- Translation: [0.185, 0.101, 1.247]   ← z = 1.247 m → CAMERA_HEIGHT_M
- Rotation: in Quaternion [...]
```

> Valeur actuelle (salle V003) : `1.393 m` surement butée haute
> `/base_footprint` → `/xtion_depth_optical_frame` donne la hauteur depuis le sol.

---

## 3. Modifier `room_settings_generator.py`

Fichier : `tiago_integration/room_settings_generator.py` (lignes 68–127)

```python
# --- Dimensions physiques (mètres) ---
ROOM_LENGTH_M: float = 8.9       # ← longueur mesurée (axe Z_mag)
ROOM_WIDTH_M:  float = 6.35      # ← largeur mesurée (axe X_mag)
ROOM_HEIGHT_M: float = 2.5       # ← hauteur plafond (généralement fixe)

# --- Position initiale TIAGo ---
TIAGO_FROM_LEFT_M:  float = 3.46 # ← distance au mur gauche (X_mag +)
TIAGO_FROM_BACK_M:  float = 1.14 # ← distance au mur derrière (Z_mag -)

# --- Caméra ---
CAMERA_HEIGHT_M: float = 1.247   # ← valeur lue via tf_echo (composante z)

# --- Grille de poses caméra ---
CAMERA_POSE_L: int = 6    # nb positions axe X_mag (~1/m pour zone navigable)
CAMERA_POSE_W: int = 2    # nb hauteurs (faible, hauteur quasi-fixe)
CAMERA_POSE_H: int = 8    # nb positions axe Z_mag (~1/m pour zone navigable)
CAMERA_POSE_N_THETA: int = 5   # angles d'élévation tête
CAMERA_POSE_N_AZIM:  int = 8   # directions horizontales

# --- Position de départ (indices grille) ---
START_POSITIONS: List[List[int]] = [
    [2, 0, 1, CAMERA_POSE_N_THETA // 2, 0],  # ← ajuster si TIAGo n'est pas au centre
]
```

---

## 4. Générer `settings.json` et `occupied_pose.pt`

```bash
conda activate cloudspace
python tiago_integration/room_settings_generator.py
```

Vérifie dans le résumé affiché :
- Dimensions pièce cohérentes avec les mesures
- Zone navigable = pièce − 2 × `WALL_MARGIN_M` (0.5 m par défaut)
- Hauteur caméra ± 0.1 m correcte
- Nombre de poses total raisonnable (ex. 6×2×8×5×8 = 3 840)

Fichiers générés :
- `data/scenes/tiago_room/settings.json`
- `data/scenes/tiago_room/occupied_pose.pt`

---

## 5. Recalibrer AMCL au départ

Avant le premier `go`, recaler AMCL à l'origine :

```bash
python tiago_commandes/room_scan_manual.py --host 10.68.0.1
Scan> pose 0 0 0
```

---

## 6. Lancer MAGICIAN

```bash
conda activate cloudspace

# Mode interactif (confirmation avant chaque pose — RECOMMANDÉ pour les premiers runs)
python tiago_integration/run_real.py \
    --host 10.68.0.1 \
    --config configs/test/test_tiago_room_config.json \
    --output_dir output_real/ \
    --n_poses 500

# Avec visualisation TSDF Open3D en temps réel
python tiago_integration/run_real.py \
    --host 10.68.0.1 \
    --config configs/test/test_tiago_room_config.json \
    --output_dir output_real/ \
    --n_poses 500 \
    --view

# Mode autonome (sans confirmation)
python tiago_integration/run_real.py \
    --host 10.68.0.1 \
    --config configs/test/test_tiago_room_config.json \
    --output_dir output_real/ \
    --n_poses 500 \
    --no_interactive
```

### Contrôles interactifs pendant le run

| Touche | Action |
|--------|--------|
| `[ENTRÉE]` | Confirmer le déplacement vers la pose proposée |
| `[s]` | Passer cette pose (skip) |
| `[v]` | Afficher le TSDF courant dans Open3D |
| `[q]` | Quitter proprement (génère le PLY final) |

---

## 7. Post-traitement automatique

À la fin du run, `run_real.py` génère automatiquement dans `output_real/` :
- `scan_final_hires_v02cm.ply` — nuage TSDF 2 cm
- `scan_final_hires_v02cm_mesh.ply` — mesh Poisson (depth=7)

Pour relancer manuellement avec filtrage des frames inclinées :

```bash
python3 tools/refusion_hires.py \
    output_real/scan_log.json \
    --max-tilt-deg 10
```
