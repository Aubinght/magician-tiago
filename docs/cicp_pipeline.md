# Pipeline CICP — fusion_cicp.py (prototype abandonné)

> Archivé depuis NOTES.md. Prototype non utilisé en production — conservé pour référence.

## Pipeline

```
Poses RTAB-Map (translation + quaternion)
    → RtabmapPoseWrapper → extrinsic_0, extrinsic_1
    → T_01_init = E0 @ inv(E1)          ← init Colored ICP
    → Colored ICP (Open3D) → T_refined, fitness
    → extrinsic_1_refined = inv(T_refined) @ E0
    → TSDFFusion.integrate() × N frames
    → extract_point_cloud() → points monde (N, 3)
    → colorize() multi-frame → 100% couverture
    → merged_cicp.ply
```

## Paramètres Colored ICP

- Downsample : voxel_size × 2 = 2 cm
- Max correspondence : voxel_size × 10 = 10 cm
- Normales : rayon 6 cm, max 30 voisins, max 100 itérations

## Colorisation multi-frame

Stratégie "premier vu = couleur conservée". Transformation monde → repère caméra avant projection.

**Bug connu :** ne pas projeter les points monde directement avec les intrinsèques — passer d'abord par l'extrinsèque.

## Statut et conclusion

Sur paires ~5 cm déplacement, RTAB-Map est fiable et l'ICP **diverge** (fitness 0.18–0.34, correction ~15 cm pour ~5 cm déplacement). L'ICP est potentiellement utile sur déplacements > 15 cm avec bon chevauchement (fitness > 0.5).

**Décision : abandonné.** TSDF direct avec poses RTAB-Map suffit. Relancer `calibration_wizard.py` en mesurant la distance réelle (étape 3) si on veut réévaluer l'ICP.
