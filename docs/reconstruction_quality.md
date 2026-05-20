# Qualité reconstruction 3D — analyses post-traitement

> Archivé depuis NOTES.md section 11b. Référence stable — mis à jour à chaque nouvelle campagne d'analyse.

## Best practices validées (2026-05-21)

Comparaisons effectuées sur le scan `Results_frames_magician/20/05_18h33/` (86 frames, pièce ~8×6m).

| Paramètre | Valeur retenue | Raison |
|---|---|---|
| `--voxel` | **0.01** (1 cm) | Nettement meilleur que 2cm, détails fins visibles |
| `--depth-max` | **3.0** | Nettement meilleur que 6m — Astra S trop bruyant au-delà |
| `--mask-rows` | **62 128** | Supprime l'artefact barre IR (couvre toutes positions observées) |
| Frames tilt | **garder** (pas de filtre) | Qualité identique avec ou sans tilt, version avec tilt plus complète |
| `--bilateral` | **non** | Aucune différence visuelle mesurée — inutile |
| mesh `--depth` | **7** | Anti-bulles, rapide |
| mesh `--density-quantile` | **0.35** | Supprime les artefacts basse densité efficacement |
| mesh `--std-ratio` | **1.5** | Nettoyage outliers plus agressif que défaut 2.0 |

**Commande de référence :**
```bash
python3 tools/refusion_hires.py output_dir/scan_log.json \
  --voxel 0.01 --depth-max 3.0 --mask-rows 62 128 --no-mesh --no-view

python3 tools/make_mesh_from_scan.py \
  output_dir/scan_final_hires_v01cm_dmax30dm_norows62-128.ply \
  --depth 7 --density-quantile 0.35 --std-ratio 1.5 --no-view \
  --output output_dir/scan_final_hires_v01cm_dmax30dm_norows62-128_q035_mesh.ply
```

**Fichiers de référence (scan 20/05_18h33) :**
- Meilleur nuage : `scan_final_hires_v01cm_dmax30dm_norows62-128.ply` (1 735k pts)
- Meilleur mesh : `scan_final_hires_v01cm_dmax30dm_norows62-128_q035_mesh.ply` (35k triangles)
- Honorable mention (mesh très propre) : `scan_final_hires_v01cm_dmax30dm_bilateral_norows64-123_q035_mesh.ply`

---

## Artefact barre horizontale — Orbbec Astra S

**Description :** bande horizontale de pixels avec une profondeur faussement faible (1–2.8 m), pleine largeur (640 px), valeur plate et constante. Apparaît systématiquement dans la partie supérieure du depth image. Artefact matériel du capteur IR structuré.

**Frames de référence ayant permis l'analyse :**

| Snapshot | Tilt | Position robot | Barre détectée |
|---|---|---|---|
| `snapshot_20260520_185427_depth.png` | 0° | [0.535, -0.861, 1.392] | y=64–122, depth=2.78 m |
| `snapshot_20260520_191240_depth.png` | 0° | — | y=67–124, depth=2.43 m |
| `snapshot_20260520_193347_depth.png` | 0° | [-2.111, 1.263, 1.393] | y=97–127, depth=1.07 m |

**Comportement :**
- Position verticale variable selon la position XY du robot (pas liée au tilt ni à la hauteur Z)
- Valeur de profondeur variable (1.07–2.78 m selon la frame)
- Décalage max observé : **33 px** (y=64 vs y=97) à tilt identique (0°)
- La barre se déplace probablement selon l'interaction projecteur IR ↔ surfaces de la scène

**Masque recommandé : `--mask-rows 62 128`** — couvre tous les cas observés avec marge de 2–5 px.

**Méthode de détection :** profil médian par ligne. Signature : rupture brutale de profondeur (> 0.25 m) sur une ligne, valeur plate sur 50–65 lignes consécutives, n_valid ≥ 500 (pleine largeur).

**Note :** `snapshot_20260520_193347` — la zone y=0-23 à 1.07 m est une vraie surface (table), pas un artefact.

---

## Filtre bilatéral — impact mesuré (2026-05-21)

Appliqué avec σ_color=0.03 m, σ_space=5 px sur les depth maps avant intégration TSDF.

**Résultat :** pas de différence visuelle notable dans CloudCompare. Le bruit capteur (~20-30 mm) n'est pas la cause principale des artefacts — le drift AMCL (3-7 cm) et la barre IR dominent.

Le `--bilateral` reste disponible comme option mais n'est pas recommandé par défaut.
