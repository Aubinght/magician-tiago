# Artefact barre IR — Orbbec Astra S

> Analyse initiale 2026-05-21. Masque révisé en 2026-06-02 après comparaison visuelle PLY.

---

## Description

Le capteur Orbbec Astra S génère systématiquement une **bande horizontale de pixels avec une profondeur faussement faible**, pleine largeur (640 px), valeur plate. Artefact matériel du capteur IR structuré.

**Masque retenu (2026-06-02) : y = 0–127** — une seule zone couvrant l'intégralité du haut de l'image.

| Zone | Lignes | Masque |
|---|---|---|
| Barre IR (toutes positions) | y = 0–127 | `--mask-rows 0 128` / `mask[:, 0:128]` |

**Comportements mesurés :**
- Position verticale variable selon la position XY du robot
- Valeur de profondeur variable (1.07–2.78 m selon la frame)
- Décalage max observé : **>45 px** entre frames
- Fréquence : présente dans la quasi-totalité des frames

---

## Impact sur MAGICIAN

Les pixels artefact ont `mask=True` dans `png_depth_to_pt()` (profondeur non-nulle, dans le zfar) → traités comme mesures valides → faux points 3D projetés en plan horizontal flottant.

Conséquences : surestimation couverture, exploration biaisée (beam search évite zones "occupées"), `full_pc` pollué.

---

## Correctifs

### Temps réel — boucle MAGICIAN (`magician_planning_tiago.py`)

Appliqué dans `process_real_frame()`, **avant le resize** (résolution native H=480) :

```python
if depth.shape[1] == 480:
    mask[:, 0:128, :, :] = False   # barre IR y=0–127
```

### Post-traitement — re-fusion TSDF (`refusion_hires.py`)

```bash
tools/refusion_hires.py scan_log.json --mask-rows 0 128
```

---

## Historique des masques

| Date | Masque | Raison |
|---|---|---|
| 2026-05-13 | `62 128` | Analyse initiale 3 snapshots |
| 2026-05-21 | `50 128` + `0 15` | Analyse frame-par-frame 86 frames |
| **2026-06-02** | **`0 128`** | Comparaison visuelle PLY — meilleur résultat |
