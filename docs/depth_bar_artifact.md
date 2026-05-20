# Artefact barre IR — Orbbec Astra S

> Analyse issue de la session 2026-05-21 sur le scan `Results_frames_magician/20/05_18h33/` (86 frames).

---

## Description de l'artefact

Le capteur Orbbec Astra S génère systématiquement une **bande horizontale de pixels avec une profondeur faussement faible**, pleine largeur (640 px), valeur plate et constante sur toute la bande. C'est un artefact matériel du capteur IR structuré : probable réflexion ou saturation du projecteur IR dans certaines configurations de scène.

**Caractéristiques mesurées :**

| Frame | Tilt | Position robot | Lignes barre | Profondeur barre |
|---|---|---|---|---|
| `snapshot_20260520_185427_depth.png` | 0° | [0.535, -0.861, 1.392] | y=64–122 | 2.78 m |
| `snapshot_20260520_191240_depth.png` | 0° | — | y=67–124 | 2.43 m |
| `snapshot_20260520_193347_depth.png` | 0° | [-2.111, 1.263, 1.393] | y=97–127 | 1.07 m |

**Comportements clés :**
- Position verticale **variable** selon la position XY du robot (pas liée au tilt ni à la hauteur Z)
- Décalage max observé : **33 px** entre les cas extrêmes (y=64 vs y=97)
- La valeur de profondeur varie aussi (1.07–2.78 m)
- Note : sur `snapshot_20260520_193347`, la zone y=0–23 à 1.07 m est une vraie surface (table), pas un artefact

**Méthode de détection :** profil médian par ligne. Signature : rupture brutale de profondeur (> 0.25 m) sur une ligne, valeur plate sur 50–65 lignes consécutives, n_valid ≥ 500 px (pleine largeur).

---

## Impact sur MAGICIAN

La barre a une profondeur non-nulle et dans le zfar → `mask=True` dans `png_depth_to_pt()` → traitée comme mesure valide.

### Pipeline de contamination

```
PNG uint16 (480×640)
  → png_depth_to_pt()         mask=True sur lignes 62–127 (profondeur "valide")
  → process_real_frame()      depth + mask chargés tels quels
  → compute_partial_point_cloud()
      project_depth_in_3D()   ~38 000 faux points projetés en 3D
                               → plan horizontal flottant à 1–3 m dans l'espace monde
  → covered_scene.fill_cells()    cellules marquées "visitées" à tort
  → surface_scene.fill_cells()    fausse surface intégrée dans SconeOcc
  → full_pc                       s'accumule à chaque frame
                                  (760 000 faux points sur 20 poses)
  → get_signed_distance_to_depth_maps()
      proxy points derrière la barre → signed distance négative
      → SconeOcc les croit "occupés"
      → beam search évite d'explorer la zone derrière la barre (fond de pièce)
```

### Conséquences sur la planification

1. **Surestimation de la couverture** : MAGICIAN croit avoir vu des zones inexistantes
2. **Exploration biaisée** : la zone derrière la fausse surface est marquée occupée → le beam search l'évite
3. **`full_pc` pollué** : croissance linéaire accélérée avec ~38 000 faux points par frame
4. **TSDF** : également affecté (fausse surface dans le nuage final) — corrigé en post-traitement par `--mask-rows`

**Impact global :** modéré sur un run court (< 10 poses), significatif sur un run long (> 20 poses) où les faux points s'accumulent et les zones non explorées à tort s'agrandissent.

---

## Correctif

### En temps réel — boucle MAGICIAN (`magician_planning_tiago.py`)

Appliqué dans `process_real_frame()`, **avant le resize** (résolution native 480 px) :

```python
if depth.shape[1] == 480:
    mask[:, 62:128, :, :] = False   # lignes 62–127 incluses
```

Conditionné sur `H=480` pour ne pas s'appliquer si le `.pt` est déjà resizé.

**Implémenté le 2026-05-21.** Voir [tiago_integration/magician_planning_tiago.py](../tiago_integration/magician_planning_tiago.py).

### En post-traitement — re-fusion TSDF (`refusion_hires.py`)

```bash
tools/refusion_hires.py scan_log.json --mask-rows 62 128
```

`depth_m[62:128, :] = 0.0` → pixels mis à zéro avant intégration TSDF.

**Recommandation :** les deux correctifs sont indépendants et complémentaires — le correctif temps réel améliore la qualité du beam search, le correctif post-traitement améliore la qualité du nuage final.

---

## Masque recommandé

**`rows 62–127` (Python slice `[62:128]`)** — couvre tous les cas observés avec une marge de 2–5 px.

Dans `refusion_hires.py` : argument `--mask-rows 62 128` (Y_MIN=62, Y_MAX=128, appliqué comme `depth[62:128, :]`).

---

## Ce qui n'est PAS l'artefact

- Lignes y=0–23 à 1.07 m dans `snapshot_20260520_193347` : vraie surface (table), profondeur correcte
- Bruit capteur général à grande distance (> 3 m) : distinct, traité par `--depth-max 3.0`
- Artefacts FK head tilt : distincts, traités par `--max-tilt-deg 10`
