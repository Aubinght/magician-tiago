# tiago_integration — TIAGo Robot Integration for MAGICIAN

Extension de MAGICIAN pour déploiement sur un robot TIAGo réel.
Le code MAGICIAN original n'est **pas modifié** — tout est dans ce package.

---

## Setup (Linux GPU, testé RTX 2070)

```bash
conda activate cloudspace

# Torch CUDA 12.1 (compatible avec drivers CUDA 12.x)
pip install torch==2.4.0+cu121 torchvision==0.19.0+cu121 --index-url https://download.pytorch.org/whl/cu121

# pytorch3d — build source OBLIGATOIRE (pas de wheel fiable)
TORCH_CUDA_ARCH_LIST="7.5" MAX_JOBS=1 pip install "git+https://github.com/facebookresearch/pytorch3d.git@stable" --no-cache-dir

# diff_gaussian_rasterization
pip install ../RaDe-GS/submodules/diff-gaussian-rasterization/ --no-build-isolation

pip install lmdb
```

Utiliser `configs/test/test_local_config.json` (`dataset_path: "./data"`, `numGPU: 0`).

---

## Dry run (sans robot)

Valide la boucle MAGICIAN complète sur données enregistrées :

```bash
conda activate cloudspace
python tiago_integration/run_dry_run.py \
  -c configs/test/test_tiago_room_config.json \
  --scan_log output_scan/13_05_20h40/scan_log.json \
  --output_dir output_dry_run/ \
  --n_poses 5
```

Le robot et la caméra sont remplacés par :
- `FakeNavigationBridge` — navigation fictive, toujours SUCCESS, sans SSH
- `ScanLogCaptureProvider` — rejoue les frames depuis `scan_log.json`

Résultat : `output_dry_run/dry_run_summary.json` + `frame_NNNN.pt`.

---

## Architecture

```
tiago_integration/
├── magician_planning_tiago.py   — boucle MAGICIAN avec capture réelle (Maillon 4)
├── capture_provider.py          — RobotCaptureProvider / ScanLogCaptureProvider
├── frame_integration.py         — CaptureResult → TSDF + .pt
├── tsdf_fusion.py               — TSDFFusion(use_gpu=None/True/False)
├── rtabmap_pose.py              — TF pose → PyTorch3D R, T
├── depth_conversion.py          — PNG uint16 → .pt MAGICIAN
├── testing.py                   — FakeNavigationBridge
└── run_dry_run.py               — script de validation
```

---

## Modules principaux

### `capture_provider.py`
- `CameraIntrinsics` — intrinsèques Orbbec Astra S (fx=521.82, fy=521.83, cx=331.75, cy=236.73)
- `ScanLogCaptureProvider(path, loop=True)` — replay séquentiel depuis `scan_log.json`
- `RobotCaptureProvider` — capture live via `capture_rgbd_with_pose_fk()`

### `tsdf_fusion.py`
- `TSDFFusion(x_min, x_max, voxel_size, use_gpu=None)` — intégration incrémentale
  - `use_gpu=None` : auto-détection Open3D CUDA
  - `use_gpu=False` : forcer CPU (utile quand MAGICIAN partage le GPU)

### `magician_planning_tiago.py`
- `compute_magician_trajectory_tiago(...)` — drop-in de `compute_magician_trajectory`
  - Si `bridge=None` ou `capture_fn=None` : mode simulation inchangé
  - Sinon : capture réelle, intégration TSDF, resize auto vers résolution MAGICIAN
  - **Sauvegarde incrémentale** : écrase `output_dir/real_run_summary.json` après chaque pose
    (`"partial": true` en cours de run, `"partial": false` à la fin via `run_real.py`)

### `testing.py`
- `FakeNavigationBridge` — expose `execute_goal()` et `last_goal`, compte les appels

---

## Notes importantes

- **Resize automatique** : `process_real_frame` redimensionne depth/rgb/mask depuis la
  résolution caméra (ex. 480×640) vers `params.image_height × params.image_width` (256×456).
- **TSDF CPU en dry run** : passer `use_gpu=False` pour éviter la contention VRAM avec MAGICIAN.
- **gt_scene vide** : sans mesh GT, `scene_coverage` est protégé par `try/except`
  et la couverture est estimée par proxy (fraction poses visitées).

Voir `NOTES.md` à la racine pour la documentation complète (calibration, conventions axes,
problèmes connus navigation, services TIAGo autonomes).
