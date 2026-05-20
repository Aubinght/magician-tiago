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
- `real_run_summary.json` avec `"partial": false` — résumé complet (coverage, stats nav, timings, bbox, FK tilt)

> **Protection anti-crash :** `real_run_summary.json` est **écrasé après chaque pose**.
> Si le run plante, le fichier contient l'état à la dernière pose réussie avec `"partial": true`.
> Les champs `config`, `scan_log`, `acquisition_*`, `reconstruction_bbox` et `fk_head_tilt_stability`
> ne sont disponibles que dans le summary final (run complet).

Pour relancer manuellement le post-traitement :

```bash
# Re-fusion avec filtrage des frames inclinées (recommandé)
python3 tools/refusion_hires.py \
    output_real/scan_log.json \
    --voxel 0.02 --depth-max 3.0 --max-tilt-deg 10 --no-mesh --no-view

# Re-fusion haute densité (1 cm — ×5 points, ×4 temps)
python3 tools/refusion_hires.py \
    output_real/scan_log.json \
    --voxel 0.01 --depth-max 3.0 --no-mesh --no-view

# Limiter à une portion du scan (ex. frames 0–49)
python3 tools/refusion_hires.py \
    output_real/scan_log.json \
    --voxel 0.02 --max-frames 49 --no-mesh --no-view

# Générer le mesh depuis un PLY existant (sans écraser les précédents)
python3 tools/make_mesh_from_scan.py \
    output_real/scan_final_hires_v02cm_dmax30dm.ply \
    --depth 7 --density-quantile 0.25 --no-view \
    --output output_real/scan_final_hires_v02cm_dmax30dm_q025_mesh.ply
```

**Options `refusion_hires.py` :** `--voxel` (taille voxel m) · `--depth-max` (portée capteur m) · `--mask-rows Y_MIN Y_MAX` (masque barre IR) · `--max-tilt-deg` (filtre FK) · `--max-frames N` · `--bilateral` · `--no-mesh` · `--no-view`

**Options `make_mesh_from_scan.py` :** `--depth` (7–11) · `--density-quantile` (0.15–0.40 anti-bulles) · `--std-ratio` (défaut 2.0, réduire à 1.5) · `--output` (chemin explicite, évite l'écrasement)

### Best practices validées (2026-05-21)

Paramètres optimaux identifiés sur scan réel TIAGo (pièce ~8×6m, Orbbec Astra S) :

```bash
# Nuage optimal
python3 tools/refusion_hires.py output_dir/scan_log.json \
    --voxel 0.01 --depth-max 3.0 --mask-rows 62 128 --no-mesh --no-view

# Mesh optimal
python3 tools/make_mesh_from_scan.py \
    output_dir/scan_final_hires_v01cm_dmax30dm_norows62-128.ply \
    --depth 7 --density-quantile 0.35 --std-ratio 1.5 --no-view \
    --output output_dir/scan_final_hires_v01cm_dmax30dm_norows62-128_q035_mesh.ply
```

| Choix | Valeur | Raison |
|---|---|---|
| voxel | 1 cm | Nettement meilleur que 2 cm |
| depth-max | 3 m | Astra S trop bruité au-delà |
| mask-rows | 62 128 | Artefact barre IR (varie y=64–127 selon position robot) |
| frames tilt | garder | Même qualité qu'sans tilt, plus complet |
| bilateral | non | Aucun gain visuel mesuré |

> **Artefact barre IR Orbbec Astra S :** bande de ~60 lignes de pixels avec une profondeur faussement faible et constante, pleine largeur (640 px).
>
> **Caractéristiques mesurées :**
> - Position verticale variable selon la position XY du robot dans la pièce (pas liée au tilt, pas liée à la hauteur Z — confirmé identique à 1 mm près)
> - Profondeur de la barre aussi variable d'une frame à l'autre (1.07 m, 2.43 m, 2.78 m observés)
> - → Artefact **optique dynamique** (interaction projecteur IR ↔ surfaces de la scène), pas une ligne morte fixe du capteur
>
> **Signature de détection** (profil médian ligne par ligne) :
> - Rupture de profondeur > 0.25 m en 1 ligne
> - Valeur plate sur 50–65 lignes consécutives
> - n_valid ≥ 500 pixels (pleine largeur)
>
> **Snapshots de référence** (diags dans `Results_frames_magician/20/05_18h33/diag_depth/`) :
> - `snapshot_20260520_185427` → barre y=64–122, depth=2.78 m, robot=[0.535, -0.861]
> - `snapshot_20260520_191240` → barre y=67–124, depth=2.43 m
> - `snapshot_20260520_193347` → barre y=97–127, depth=1.07 m, robot=[-2.111, 1.263] — note : y=0-23 à 1.07 m = table réelle, pas un artefact
>
> **Masque `62 128`** couvre tous les cas observés (+5 px de marge de chaque côté).
>
> **Mesh de référence validé :** `scan_final_hires_v01cm_dmax30dm_bilateral_norows64-123_q035_mesh.ply` — jugé "très très bien" (1.4M pts, masque 64-123 légèrement plus étroit mais résultat visuel excellent).
>
> Voir section 11b de NOTES.md pour l'analyse complète.
