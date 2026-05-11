# test_tsdf_fusion_reel_RTABMAP — Résumé de fonctionnement

## Objectif

Fusionner deux prises RGB-D réelles (caméra Astra S sur TIAGo) en un seul nuage de points 3D propre, en utilisant les poses fournies par RTAB-Map.

## Pipeline en 5 étapes

### 1. Chargement des frames (`load_frame`)
- Lit deux paires (RGB .jpg + depth .png uint16 en mm)
- Convertit la depth en mètres (÷ 1000)
- Filtre les pixels invalides (hors plage 0.1–8.0 m)
- Redimensionne si nécessaire à 640×480

### 2. Projection debug (`depth_to_pcd`)
- Reprojette chaque image de profondeur en nuage de points 3D dans le repère caméra, via les paramètres intrinsèques (fx, fy, cx, cy)
- Sauvegarde `frame0_reel.ply` et `frame1_reel.ply` pour inspection

### 3. Poses RTAB-Map → matrices extrinsèques
- Les poses `map → camera` (translation + quaternion) sont lues depuis RTAB-Map via `RtabmapPoseWrapper`
- Converties en matrices 4×4 extrinsèques `world → camera`
- **Aucun recalage ICP supplémentaire** : le code fait confiance aux poses RTAB-Map, qui sont déjà affinées (loop closure, graph optimization)

### 4. Fusion TSDF (`TSDFFusion.integrate`)
- Un volume TSDF (Truncated Signed Distance Function) est créé sur la scène entière
- Chaque frame est intégrée avec sa pose : pour chaque voxel, la distance signée à la surface est mise à jour par moyennage pondéré
- **Bénéfice vs simple superposition de nuages :** suppression des doublons, lissage du bruit depth, renforcement des zones vues plusieurs fois

### 5. Extraction et colorisation
- `extract_point_cloud()` extrait les points sur la surface iso (distance ≈ 0)
- Colorisation par reprojection sur la frame 0 (debug rapide)
- Sauvegarde `merged_reel.ply` (nuage fusionné coloré)

## Rôle de TSDF vs simple fusion de nuages

| Simple superposition | TSDF |
|---|---|
| Points dupliqués aux zones communes | Moyenne des mesures → surface unique |
| Bruit depth conservé | Bruit lissé par accumulation |
| Surfaces "épaisses" | Surface propre extraite par iso-surface |

La TSDF est particulièrement utile avec de nombreuses frames. Avec seulement 2 frames, le bénéfice principal est la **cohérence géométrique** (pas de doublons).

## Comparaison avec la version sans RTAB-Map (`test_tsdf_fusion_reeles`)

Sans RTAB-Map, c'est un **ICP** (Iterative Closest Point) qui estime la pose relative entre les deux frames, en cherchant la transformation qui minimise la distance entre les points communs des deux nuages.

| | `test_tsdf_fusion_reeles` | `test_tsdf_fusion_reel_RTABMAP` |
|---|---|---|
| Source des poses | L'ICP calcule la transformation en alignant les deux nuages de points entre eux | RTAB-Map fournit directement la pose de chaque caméra dans la carte globale |
| Référentiel monde | La caméra 0 est posée comme origine du monde (extrinsic = identité) | Le repère monde est la carte globale construite par RTAB-Map |
| Robustesse | Dépend du chevauchement visuel entre les deux frames — si le robot a trop bougé, le fitness ICP sera faible et la fusion approximative | Dépend de la qualité de localisation RTAB-Map, mais les poses sont déjà affinées par loop closure et graph optimization |
| Usage typique | Traitement offline, sans robot connecté | Traitement online sur TIAGo, avec RTAB-Map qui tourne en parallèle |

## Paramètres clés

| Paramètre | Valeur | Signification |
|---|---|---|
| `VOXEL_SIZE` | 0.01 m | Résolution du volume (1 cm) |
| `MAX_DEPTH` | 8.0 m | Portée max Astra S |
| `DEPTH_SCALE` | 1000.0 | PNG uint16 mm → mètres |
| `FX, FY` | 521.82, 521.83 | Focales caméra (pixels) |
| `CX, CY` | 331.75, 236.73 | Point principal (pixels) |

## Fichiers produits

- `merged_reel.ply` — nuage fusionné coloré (à visualiser dans MeshLab / CloudCompare)
- `frame0_reel.ply` — nuage frame 0 seul (repère caméra, debug)
- `frame1_reel.ply` — nuage frame 1 seul (repère caméra, debug)

---

# test_tsdf_fusion_reel_RTABMAP_colored_icp — Raffinement Colored ICP

## Motivation

RTAB-Map fournit des poses précises (~1–5 cm en intérieur), mais avec des voxels de 1 cm cette erreur reste visible : bords d'objets dédoublés, surfaces floues. Les scènes visées contiennent des **sols, des murs et des surfaces complexes**, ce qui réunit deux types de contraintes complémentaires — géométrie plane ET texture. Le Colored ICP exploite exactement cette combinaison.

## Les 4 options de raffinement envisagées

| Option | Principe | Adapté à notre scène ? | Coût calcul | Raison d'écarter |
|---|---|---|---|---|
| **ICP point-to-point** | Minimise la distance entre paires de points les plus proches | Non idéal — se perd sur les surfaces planes (pas de contrainte de normale) | Faible | Déjà utilisé dans `test_tsdf_fusion_reeles` ; insuffisant pour les murs lisses |
| **ICP point-to-plane** | Minimise la distance d'un point à la surface (normale) | Bon sur les surfaces planes (sols, murs) | Moyen | Ne contraint pas la direction tangentielle sur une surface plane texturée |
| **Colored ICP** | Combine point-to-plane ET cohérence de couleur RGB | Très bon — les deux types de surface apportent chacun une contrainte | Moyen | **Choix retenu** |
| **FPFH + RANSAC puis ICP** | Recalage global par descripteurs géométriques locaux, puis affinement | Utile si la pose initiale est très mauvaise (> 20 cm d'erreur) | Élevé | Ici la pose RTAB-Map est déjà proche ; RANSAC serait surdimensionné |

## Pourquoi Colored ICP

Sur une scène composée de sols, murs et surfaces complexes :
- Les **murs et sols lisses** ont peu de texture mais des normales bien définies → contrainte géométrique (point-to-plane)
- Les **surfaces complexes et texturées** (objets, meubles) ont des couleurs distinctives mais des normales moins fiables → contrainte couleur

Le Colored ICP combine les deux termes dans la même optimisation. Si une zone est lisse, c'est la géométrie qui domine ; si elle est texturée, c'est la couleur. Il n'y a rien à choisir manuellement.

## Pipeline du script

```
Frames RGB-D  →  depth_to_pcd (avec couleurs)
                         ↓
Poses RTAB-Map  →  T_01_init (pose relative)
                         ↓
              Colored ICP (init = T_01_init)
                         ↓
              extrinsic_1_refined = inv(T_refined) @ E0
                         ↓
              TSDF integrate × 2  →  merged_reel_cicp.ply
```

## Détails d'implémentation

**Calcul de l'init ICP depuis les poses RTAB-Map :**
```
T_01_init = E0 @ inv(E1)
```
où `E0`, `E1` sont les extrinsèques world→camera fournies par RTAB-Map.
Cela donne la transformation qui amène les points de la caméra 1 dans le repère de la caméra 0.

**Recalcul de l'extrinsèque après ICP :**
```
extrinsic_1_refined = inv(T_refined) @ E0
```
`E0` reste fixe (ancrage RTAB-Map) ; seule la pose de la caméra 1 est raffinée.

**Paramètres Colored ICP :**
- Downsample : `voxel_size × 2 = 2 cm`
- Max correspondence : `voxel_size × 10 = 10 cm`
- Normales : rayon `voxel_size × 6 = 6 cm`, max 30 voisins
- Max itérations : 100

**Interprétation du fitness :**
- `fitness > 0.5` : bon chevauchement, résultat fiable
- `fitness 0.3–0.5` : acceptable, correction utilisée avec prudence
- `fitness < 0.3` : chevauchement insuffisant, init RTAB-Map conservée telle quelle

## Décision finale : Colored ICP retenu

Le Colored ICP est conservé comme pipeline de référence car l'objectif est le **chaînage robuste de frames sur le long terme**. Même quand la correction est faible sur une paire donnée, le raffinement évite l'accumulation de drift sur des dizaines de frames. RTAB-Map seul suffit pour deux frames proches, mais les erreurs s'accumulent au fil du temps.

## Colorisation multi-frame

Les points extraits du TSDF (en coordonnées monde) sont colorisés par reprojection successive sur chaque frame dans l'ordre chronologique :
- Frame 0 colore les points dans son champ de vue
- Frame 1 complète les points non encore couverts
- Stratégie **"premier vu = couleur conservée"** : extensible à N frames sans modifier la logique

Résultat : **100% des points colorés** sur toutes les paires testées.

---

## Expérimentations sur données réelles

Les poses sont issues du log ROS (`snap_rgbd_pose`), capturées simultanément aux images.

### Expérience 1 — `185440` / `185452` (12 s d'écart)

```
Frames       : snapshot_20260506_185440  +  snapshot_20260506_185452
Déplacement RTAB-Map : 4.77 cm
Depth frame0 : 0.89–7.95 m  |  frame1 : 2.56–7.95 m
```

```
Colored ICP : fitness=0.343  rmse=3.65 cm
Correction vs RTAB-Map : 14.55 cm
```

| Variante | Points | Colorisation |
|---|---|---|
| RTAB-Map seul | 132 934 pts | 100% (f0=78 192  f1=54 742) |
| RTAB-Map + ICP | 133 781 pts | 100% (f0=81 807  f1=51 974) |

**Analyse :** fitness=0.343 est limite. La correction de 14.55 cm est 3× le déplacement réel, ce qui est suspect. Cause probable : frame 1 commence à 2.56 m (contre 0.89 m pour frame 0) — les objets proches absents de frame 1 réduisent le chevauchement et l'ICP manque d'ancres fiables. Les deux nuages sont visuellement très similaires → RTAB-Map est fiable sur cette paire.

### Expérience 2 — `184954` / `185003` (9 s d'écart)

```
Frames       : snapshot_20260506_184954  +  snapshot_20260506_185003
Déplacement RTAB-Map : 4.79 cm
Depth frame0 : 0.81–4.00 m  |  frame1 : 0.75–3.78 m
```

```
Colored ICP : fitness=0.181  rmse=1.16 cm
Correction vs RTAB-Map : 13.74 cm
```

| Variante | Points | Colorisation |
|---|---|---|
| RTAB-Map seul | 19 110 pts | 100% (f0=13 177  f1=5 933) |
| RTAB-Map + ICP | 18 005 pts | 100% (f0=12 033  f1=5 972) |

**Analyse :** fitness=0.181 est trop faible (< 0.30) — l'ICP n'a trouvé des correspondances que sur 18% des points. Le rmse de 1.16 cm est excellent mais pas significatif avec si peu de correspondances. La correction de 13.74 cm est à nouveau ~3× le déplacement réel. Scène moins riche (depth limitée à 4 m, peu de texture sur cette vue).

### Bilan des deux expériences

Les deux paires présentent le même motif : **correction ICP ~3× le déplacement RTAB-Map, fitness < 0.35**. Cela s'explique par le fait que les deux captures sont faites à l'arrêt, très proches l'une de l'autre (~5 cm). Le Colored ICP apportera sa valeur ajoutée sur des paires avec :
- Un déplacement plus grand (>15 cm)
- Un bon chevauchement visuel (fitness > 0.5)
- Des plages de depth similaires entre les deux frames

## Fichiers produits

| Fichier | Contenu |
|---|---|
| `merged_rtabmap.ply` | Fusion avec poses RTAB-Map brutes |
| `merged_cicp.ply` | Fusion avec poses raffinées par Colored ICP |
| `frame0_reel.ply` | Nuage frame 0 seul (repère caméra, debug) |
| `frame1_reel.ply` | Nuage frame 1 seul (repère caméra, debug) |
