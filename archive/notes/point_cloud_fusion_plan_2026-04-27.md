# Plan : Fusion de nuages de points pour l'intégration MAGICIAN → TIAGo

## Contexte

**Architecture réelle :**
- PC externe Linux + GPU Nvidia → fait tourner MAGICIAN, envoie les commandes de pose
- TIAGo de PAL Robotics ← reçoit les commandes, publie données capteurs via ROS 2
- La reconstruction 3D doit être **en temps réel** : MAGICIAN lit la carte courante pour son beam search (sélection de la prochaine pose)

**Ce que TIAGo fournit déjà (PAL OS 25.01) :**
- `/torso_front_camera/depth/color/points` — nuage XYZRGB en repère caméra (PointCloud2)
- `/torso_front_camera/depth/image_rect_raw` — depth métrique en mètres
- Pose du robot : `/amcl_pose` ou TF tree (`base_link` → `torso_front_camera_depth_optical_frame`)
- SLAM Toolbox 2D pré-installé (laser only), OctoMap **non** pré-installé

---

## Point clé architectural — MAGICIAN ne peut PAS traiter des scènes non bornées

La classe `Scene` (`macarons/utility/macarons_utils.py` L.4679-4725) est initialisée avec des bornes 3D fixes :
```python
Scene(x_min=tensor([x, y, z]), x_max=tensor([x, y, z]), grid_l=5, grid_w=3, grid_h=5)
```
- La grille est allouée entièrement à l'init (nombre de cellules fixe, capacité fixe = 1000 pts/cellule).
- `fill_cells` commence par `get_pts_in_bounding_box()` → **tous les points hors bornes sont silencieusement ignorés**.
- Tailles typiques par scène réelle : ~20 m × 4 m × 7 m (settings.json par scène).

**Conséquence directe pour TIAGo :** l'utilisateur doit définir les bornes de la scène avant de démarrer. MAGICIAN ne s'adapte pas dynamiquement à un espace inconnu.

---

## 1. Pourquoi remplacer la fusion actuelle de MAGICIAN

| Composant actuel | Problème |
|---|---|
| `full_pc` (vstack) `magician_planning.py` L.424-490 | Croissance linéaire non bornée (~580 000 pts / 100 poses) ; aucune déduplication |
| `fill_surface_scene` `macarons_utils.py` L.580-641 | Sous-échantillonnage aléatoire de `full_pc` → qualité surface médiocre ; reset complet toutes les 20 poses |
| `Cell.fill` / `covered_scene` | **Conserver tel quel** — c'est ce que le beam search interroge ; déduplication locale suffisante |

**Cible de remplacement :** uniquement `full_pc` + `fill_surface_scene`.
`covered_scene` et `Cell.fill` restent inchangés.

---

## 2. Format des entrées — compatibilité vérifiée

**`fill_surface_scene(surface_scene, full_pc, ..., full_pc_colors=None)`**
- `full_pc` : `torch.Tensor (N, 3)` — points 3D en repère **monde**, flottants
- `full_pc_colors` : `torch.Tensor (N, 3)` ou `None`

**`surface_scene.fill_cells(pts, features=None)`**
- `pts` : `torch.Tensor (N, 3)` en repère **monde**

Le TSDF extrait des points Open3D → conversion `torch.from_numpy(pts).float()` → **compatible directement**.

**Format depth TIAGo vs MAGICIAN :**
- MAGICIAN simulation : zbuf pytorch3d (NDC, dimensionless) → `fov_cameras.unproject_points()`
- TIAGo réel : depth métrique (mètres) + intrinsics RealSense + pose TF → **on bypasse `compute_partial_point_cloud` et on alimente le TSDF directement**

---

## 3. Méthode retenue : TSDF borné sur GPU, fallback CPU

### Pourquoi TSDF borné (pas ScalableTSDFVolume)
MAGICIAN étant borné, utiliser un TSDF borné qui correspond aux mêmes bornes est suffisant et plus simple/rapide. Le ScalableTSDFVolume (sparse, non borné) n'apporte rien si MAGICIAN ne peut pas exploiter les zones hors bornes.

### GPU (chemin principal) — `open3d.t.geometry.VoxelBlockGrid`
- API Tensor d'Open3D ≥ 0.16, CUDA natif, allocation sparse
- ~5-10 ms/frame sur GPU moderne
- Extrait le nuage de surface en ~1 ms

### CPU (fallback) — `open3d.pipelines.integration.TSDFVolume`
- API legacy, pur CPU, plus simple
- Vitesse non critique pour le fallback
- Même interface de sortie (extraction point cloud)

---

## 4. Architecture du pipeline

```
TIAGo (ROS 2)
  ├─ /torso_front_camera/depth/image_rect_raw  (depth métrique, mètres)
  ├─ /torso_front_camera/color/image_raw        (RGB)
  └─ TF : base_link → torso_front_camera_depth_optical_frame
              │
              │  rclpy subscription (PC externe Linux)
              ▼
[1] Conversion ROS → Open3D
    depth (uint16 mm → float32 m) + RGB + intrinsics (camera_info)
    + pose caméra → world depuis TF
              │
              ▼
[2] TSDF Integration — Open3D (GPU ou CPU selon disponibilité)
    bornes identiques aux bornes de la Scene MAGICIAN
    voxel_size = résolution cellule MAGICIAN (~0.05 m)
    sdf_trunc = 3 × voxel_size
              │
              ├─ toutes les N poses (comme recompute_surface_every_n_loop)
              ▼
[3] extract_point_cloud()  →  torch.Tensor (M, 3)  repère monde
              │
              ▼
[4] fill_surface_scene(surface_scene, extracted_pc)
    ← remplace l'ancien full_pc + fill_surface_scene aléatoire
              │
    covered_scene.fill_cells(part_pc)  ← INCHANGÉ (beam search)
              │
              ▼
[5] MAGICIAN beam search → prochaine pose
    → commande envoyée à TIAGo
```

---

## 5. Module à créer : `macarons/utility/tsdf_fusion.py`

```python
import open3d as o3d
import open3d.core as o3c
import numpy as np
import torch


class TSDFFusion:
    """
    TSDF fusion bornée pour MAGICIAN.
    GPU si disponible (VoxelBlockGrid), sinon CPU (TSDFVolume legacy).
    Les bornes (x_min, x_max) doivent correspondre à celles de la Scene MAGICIAN.
    """

    def __init__(self, x_min, x_max, voxel_size=0.05):
        self.voxel_size = voxel_size
        self.sdf_trunc = 3.0 * voxel_size
        self.use_gpu = o3c.cuda.is_available()

        if self.use_gpu:
            device = o3c.Device("CUDA:0")
            self.vbg = o3d.t.geometry.VoxelBlockGrid(
                attr_names=('tsdf', 'weight', 'color'),
                attr_dtypes=(o3c.float32, o3c.float16, o3c.uint8),
                attr_channels=((1,), (1,), (3,)),
                voxel_size=voxel_size,
                block_resolution=16,
                block_count=50000,
                device=device,
            )
        else:
            # Bornes converties en longueur de côté pour TSDFVolume (cube)
            lengths = np.array(x_max) - np.array(x_min)
            max_dim = float(np.max(lengths))
            self.volume = o3d.pipelines.integration.UniformTSDFVolume(
                length=max_dim,
                resolution=int(max_dim / voxel_size),
                sdf_trunc=self.sdf_trunc,
                color_type=o3d.pipelines.integration.TSDFVolumeColorType.RGB8,
            )
            self.origin = np.array(x_min, dtype=np.float64)

    def integrate(self, depth_np, color_np, intrinsic_o3d, extrinsic_4x4):
        """
        depth_np  : np.ndarray (H, W) float32, mètres
        color_np  : np.ndarray (H, W, 3) uint8
        intrinsic_o3d : open3d.camera.PinholeCameraIntrinsic
        extrinsic_4x4 : np.ndarray (4, 4) world-to-camera
        """
        depth_img = o3d.geometry.Image((depth_np * 1000).astype(np.uint16))
        color_img = o3d.geometry.Image(color_np)
        rgbd = o3d.geometry.RGBDImage.create_from_color_and_depth(
            color_img, depth_img,
            depth_scale=1000.0, depth_trunc=6.0, convert_rgb_to_intensity=False,
        )
        if self.use_gpu:
            depth_t = o3d.t.geometry.Image.from_legacy(depth_img).cuda()
            color_t = o3d.t.geometry.Image.from_legacy(color_img).cuda()
            intr = o3c.Tensor(intrinsic_o3d.intrinsic_matrix, dtype=o3c.float64)
            extr = o3c.Tensor(extrinsic_4x4, dtype=o3c.float64)
            self.vbg.integrate(depth_t, color_t, intr, extr,
                               depth_scale=1000.0, depth_max=6.0)
        else:
            self.volume.integrate(rgbd, intrinsic_o3d, extrinsic_4x4)

    def extract_point_cloud(self) -> torch.Tensor:
        """Retourne (N, 3) torch float32 en repère monde."""
        if self.use_gpu:
            pcd = self.vbg.extract_point_cloud(weight_threshold=1.0)
            pts = pcd.point.positions.cpu().numpy()
        else:
            pcd = self.volume.extract_point_cloud()
            pts = np.asarray(pcd.points) + self.origin
        return torch.from_numpy(pts).float()
```

---

## 6. Modifications dans `magician_planning.py`

### Avant (à retirer)
```python
full_pc = torch.vstack((full_pc, frame_data['part_pc']))
if pose_i % params.recompute_surface_every_n_loop == 0:
    fill_surface_scene(surface_scene, full_pc, ...)
```

### Après
```python
# init (une fois, avant la boucle)
tsdf = TSDFFusion(x_min=scene_params['x_min'], x_max=scene_params['x_max'],
                  voxel_size=params.cell_resolution)

# dans la boucle, après capture de la frame
tsdf.integrate(depth_np, color_np, intrinsic_o3d, extrinsic_4x4)
if pose_i % params.recompute_surface_every_n_loop == 0:
    extracted_pc = tsdf.extract_point_cloud()  # torch (N, 3)
    fill_surface_scene(surface_scene, extracted_pc,
                       random_sampling_max_size=params.random_sampling_max_size)
# covered_scene.fill_cells(frame_data['part_pc']) — INCHANGÉ
```

---

## 7. Fichiers critiques

| Fichier | Action |
|---|---|
| `macarons/testers/magician_planning.py` | Retirer `full_pc` vstack + remplacer appel `fill_surface_scene` |
| `macarons/utility/tsdf_fusion.py` | **Créer** — classe `TSDFFusion` |
| `macarons/utility/macarons_utils.py` | `fill_surface_scene`, `fill_cells`, `Cell.fill` — **inchangés** |
| `configs/test/*.json` ou `data/scenes/*/settings.json` | Lire `x_min`, `x_max`, `cell_resolution` pour init TSDF |

---

## 8. Vérification

1. `python -c "import open3d as o3d; print(o3d.core.cuda.is_available())"` → vérifie GPU
2. Test unitaire : intégrer 10 frames synthétiques, vérifier que `extract_point_cloud()` retourne des points cohérents avec les bornes MAGICIAN
3. Benchmark : mesurer latence `integrate()` + `extract_point_cloud()` — cible < 15 ms/frame sur GPU
4. Test bout-en-bout : remplacer `fill_surface_scene` sur une scène de test MAGICIAN, vérifier que la couverture finale est ≥ à la méthode aléatoire actuelle
5. Fallback CPU : forcer `o3d.core.cuda.is_available()` à False, vérifier que `TSDFVolume` produit un résultat correct (vitesse non critique)
