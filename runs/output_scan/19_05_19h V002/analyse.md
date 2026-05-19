Plusieurs problemes sont visibles :
- au cours des acquisitions le mur du fond n'est pas situé au meme endroit
- il y a ds objets "volants" qui nexistent en réalité mais qui sont présents dans la piece, l'image     "rgb_path": "captured_data/snapshot_20260519_185739_rgb.jpg",
    "depth_path": "captured_data/snapshot_20260519_185739_depth.png",
    "ply_path": "output_scan/scan_0001.ply", en est d'abord elle meme responsable.

---

## Ce qu'on a trouvé

### Bruit capteur

Sur les 10 dernières frames de captured_data : 38% de pixels manquants en moyenne,
bruit local moyen 12mm (jusqu'à 35mm sur les scènes lointaines). La frame 185739
(frame 1 du scan) est la pire : médiane profondeur 3.96m, bruit 29mm — l'Astra S
n'est vraiment fiable que jusqu'à ~3m.

Les flying pixels (sauts de profondeur aux bords d'objets) ne sont que 1.8% en
moyenne — ce n'est pas eux le problème.

### Pourquoi les objets volants persistent

On a essayé dans l'ordre :

- **border crop 50px** : retire les artefacts de bord de frame. Aucun effet visible.
- **depth-max 3m** : coupe 40% des points, améliore le bruit, mais les objets volants restent.
- **exclure les frames 1, 2, 7, 10** : ces 4 frames avaient des poses RTAB-Map
  clairement fausses (points projetés à Y=3.5m, impossible dans une pièce de 3m).
  Après exclusion sur 13 frames : toujours des objets volants.
- **cutoff Z ≤ 2m** : retire 6500 points de plafond. Mesh Poisson réussi, objets
  volants toujours là.

La vraie cause : la caméra est à 1.2m de hauteur et regarde horizontalement. Elle
voit le bas des murs et la zone médiane, mais pas la transition haut des murs → plafond.
Poisson essaie de fermer les surfaces avec ce qu'il a et invente des dalles dans le vide.
Ce n'est pas un artefact de capteur mais un problème de couverture angulaire — on
n'a tout simplement pas scanné le haut de la pièce.

La solution serait des captures avec tête inclinée vers le haut, mais l'erreur FK
connue (~10cm pour tilt > 10°) rendrait les poses encore moins fiables.

### Frames à poses suspectes

Frames 2, 7, 10 : cam_y positif (+0.14 à +0.29m) et points projetés jusqu'à Y=3.5m.
Frames 4, 6, 9, 12, 13 : cam_y négatif, zéro point aberrant. Corrélation nette →
drift AMCL ou loop closure RTAB-Map raté sur ces 3 navigations.

### Fichiers générés

- `scan_final_hires_v02cm_dmax40dm.ply` — 17 frames, référence brute
- `scan_final_hires_v02cm_dmax30dm.ply` — 17 frames, dmax 3m
- `scan_excl_1_2_7_10_pcd.ply` — 13 frames, nuage brut
- `scan_excl_1_2_7_10_zcut2m_mesh.ply` — 13 frames, Z≤2m, meilleur mesh obtenu
