# Artefact barre IR — Orbbec Astra S

> Analyse initiale session 2026-05-21 (3 snapshots). Raffinée par analyse frame-par-frame via `view_scan_frames.py` + `view_annotations.json` (86 frames, scan 20/05_18h33).

---

## Description — deux zones distinctes

Le capteur Orbbec Astra S génère systématiquement des zones de pixels avec une **profondeur faussement faible**, pleine largeur (640 px), valeur plate. Artefact matériel du capteur IR structuré.

**Deux zones identifiées (analyse frame-par-frame 2026-05-21) :**

| Zone | Lignes | Fréquence | Condition | Masque |
|---|---|---|---|---|
| **Barre principale** | y = 50–127 | ~90% des frames | Position XY variable | `--mask-rows 50 128` |
| **Bande top** | y = 0–14 | ~7% des frames | Surtout tilt ±30° | `--mask-rows-2 0 15` |

**Cas le plus sévère observé :** frame 62 / timestamp 192206, tilt=−30° — barre démarre à y≈52.

**Anciennes valeurs (dépassées) :** `62–128` — insuffisantes, la barre démarre dès y≈50 sur plusieurs frames.

**Caractéristiques mesurées (snapshots initiaux) :**

| Frame | Tilt | Position robot | Lignes barre | Profondeur barre |
|---|---|---|---|---|
| `snapshot_20260520_185427_depth.png` | 0° | [0.535, -0.861, 1.392] | y=64–122 | 2.78 m |
| `snapshot_20260520_191240_depth.png` | 0° | — | y=67–124 | 2.43 m |
| `snapshot_20260520_193347_depth.png` | 0° | [-2.111, 1.263, 1.393] | y=97–127 | 1.07 m |

**Comportements clés :**
- Position verticale **variable** selon la position XY du robot (pas liée au tilt ni à la hauteur Z)
- Décalage max observé : **>45 px** (y=50 vs y=97)
- La valeur de profondeur varie aussi (1.07–2.78 m)
- Bande top (y=0–14) liée au tilt : probablement plafond ou réflexion projecteur à grand angle

**Méthode de détection :** profil médian par ligne. Signature : rupture brutale de profondeur (> 0.25 m), valeur plate sur ≥50 lignes consécutives, n_valid ≥ 500 px (pleine largeur).

---

## Impact sur MAGICIAN

Les deux zones ont `mask=True` dans `png_depth_to_pt()` (profondeur non-nulle, dans le zfar) → traitées comme mesures valides.

### Pipeline de contamination

```
PNG uint16 (480×640)
  → png_depth_to_pt()         mask=True sur zones artefact (profondeur "valide")
  → process_real_frame()      depth + mask chargés tels quels
  → compute_partial_point_cloud()
      project_depth_in_3D()   ~50 000 faux points projetés en 3D (zones 50–127 + 0–14)
                               → plan(s) horizontal(aux) flottant(s) à 1–3 m dans le monde
  → covered_scene.fill_cells()    cellules marquées "visitées" à tort
  → surface_scene.fill_cells()    fausse surface intégrée dans SconeOcc
  → full_pc                       s'accumule (~1M faux points sur 20 poses)
  → get_signed_distance_to_depth_maps()
      proxy points derrière la barre → signed distance négative
      → SconeOcc les croit "occupés" → beam search évite ces zones
```

### Conséquences sur la planification

1. **Surestimation de la couverture** : MAGICIAN croit avoir vu des zones inexistantes
2. **Exploration biaisée** : zones derrière les fausses surfaces marquées occupées → beam search les évite
3. **`full_pc` pollué** : croissance accélérée
4. **TSDF** : également affecté — corrigé en post-traitement par `--mask-rows`

---

## Correctifs

### En temps réel — boucle MAGICIAN (`magician_planning_tiago.py`)

Appliqué dans `process_real_frame()`, **avant le resize** (résolution native H=480) :

```python
if depth.shape[1] == 480:
    mask[:, 50:128, :, :] = False   # barre principale y=50–127
    mask[:,  0: 15, :, :] = False   # bande top y=0–14
```

Conditionné sur `H=480` pour ne pas s'appliquer si le `.pt` est déjà resizé.

**Implémenté le 2026-05-21** (valeurs initiales 62–128 corrigées en 50–128 + 0–15).

### En post-traitement — re-fusion TSDF (`refusion_hires.py`)

```bash
tools/refusion_hires.py scan_log.json --mask-rows 50 128 --mask-rows-2 0 15
```

---

## Masques recommandés

| Zone | Post-traitement | Temps réel |
|---|---|---|
| Barre principale | `--mask-rows 50 128` | `mask[:, 50:128]` |
| Bande top | `--mask-rows-2 0 15` | `mask[:, 0:15]` |

---

## Ce qui n'est PAS l'artefact

- Lignes y=0–23 à 1.07 m dans `snapshot_20260520_193347` : vraie surface (table), profondeur correcte
- Bruit capteur général à grande distance (> 3 m) : traité par `--depth-max 3.0`
- Artefacts FK head tilt : traités par `--max-tilt-deg 10`
