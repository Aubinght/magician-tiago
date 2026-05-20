# Setup machine Linux GPU — tiago-Alienware-m15

> Archivé depuis NOTES.md section 16. Référence one-shot — utile uniquement lors d'un re-setup.

## Configuration matérielle

| Composant | Valeur |
|---|---|
| GPU | NVIDIA GeForce RTX 2070 (8 GB VRAM, compute 7.5 — Turing) |
| CUDA driver | 595.58.03 (CUDA 13.2) |
| OS | Ubuntu Linux, kernel 7.0.0-14-generic |
| Conda env principal | `cloudspace` (Python 3.9) |

## Stack Python validée

```
torch==2.4.0+cu121          ← CUDA 12.1 vs driver 12.9 = warning mineur seulement
torchvision==0.19.0+cu121
pytorch3d                   ← build depuis source OBLIGATOIRE (voir ci-dessous)
diff_gaussian_rasterization ← build depuis RaDe-GS/submodules/
lmdb
```

## Commandes d'installation (ordre impératif)

```bash
conda activate cloudspace

# 1. Torch
pip install torch==2.4.0+cu121 torchvision==0.19.0+cu121 --index-url https://download.pytorch.org/whl/cu121

# 2. pytorch3d — source OBLIGATOIRE, pas de wheel pré-compilé compatible
#    MAX_JOBS=1 et TORCH_CUDA_ARCH_LIST="7.5" sont INDISPENSABLES pour ne pas crasher la RAM
TORCH_CUDA_ARCH_LIST="7.5" MAX_JOBS=1 pip install "git+https://github.com/facebookresearch/pytorch3d.git@stable" --no-cache-dir

# 3. diff_gaussian_rasterization
pip install RaDe-GS/submodules/diff-gaussian-rasterization/ --no-build-isolation

# 4. Autres dépendances
pip install lmdb
```

## Lancer le test

```bash
conda activate cloudspace
python test_magician_planning.py -c configs/test/test_local_config.json
```

`configs/test/test_local_config.json` :
- `dataset_path: "./data"` (les scènes sont dans `data/` et non `data/Macarons++/`)
- `numGPU: 0` (index du GPU, pas "pas de GPU")
- `test_scenes: ["neuschwanstein"]` pour tester sur une seule scène

## Obstacles rencontrés et solutions

| Obstacle | Cause | Solution |
|---|---|---|
| `ModuleNotFoundError: torch` | Mauvais env conda (`base` au lieu de `cloudspace`) | `conda activate cloudspace` |
| `libtorch_cpu.so: cannot enable executable stack` | Politique sécurité kernel Linux | Pas rencontré avec torch 2.4.0+cu121 |
| `KeyError: 'allocated_bytes.all.current'` dans `memory_summary()` | Bug torch 2.0.0.post4 CPU-only | Réinstaller torch cu121 — **ne pas modifier macarons_utils.py** |
| `torch.cuda.is_available() = False` | torch 2.0.0.post4 dans cloudspace était un build CPU | Réinstaller torch 2.4.0+cu121 |
| `CUDA error: invalid device ordinal` | `numGPU: 1` dans config = cuda:1, mais un seul GPU | Mettre `numGPU: 0` dans `test_tiago_room_config.json` |
| pytorch3d `undefined symbol` | pytorch3d compilé contre une autre version de torch | Réinstaller pytorch3d depuis source après chaque changement de torch |
| `libcudart.so.11.0: No such file` | Wheel pré-compilé pytorch3d fbaipublicfiles compilé contre CUDA 11 malgré URL `cu121` | **Aucun wheel pré-compilé fiable** — build source uniquement |
| pytorch3d build source crash RAM | Trop de jobs parallèles | `MAX_JOBS=1 TORCH_CUDA_ARCH_LIST="7.5"` |
| `RuntimeError: CUDA version mismatch (11.8 vs 12.9)` | torch+cu118 avec système CUDA 12.9 = mismatch majeur bloquant | Utiliser torch+cu121 (mismatch mineur = warning seulement) |
| `FileNotFoundError: ./data/Macarons++/neuschwanstein` | Config par défaut pointe vers `data/Macarons++/` | Utiliser `configs/test/test_local_config.json` |

## Bugs résolus lors du dry run (2026-05-19)

| Bug | Cause | Fichier corrigé |
|---|---|---|
| `FileNotFoundError: macarons_default_training_config.json` | Chemin hardcodé vers `configs/test/` au lieu de `configs/macarons/` | `run_dry_run.py` |
| `AttributeError: 'NoneType'.verts_list()` | `setup_test_scene(mesh=None)` ne gère pas l'absence de mesh GT | `run_dry_run.py` → `setup_tiago_room_scenes()` local |
| `AttributeError: 'Params' has no 'cell_resolution'` | `cell_resolution` est sur `Scene`, pas `Params` | `run_dry_run.py` → utiliser `test_resolution` |
| `o3c has no attribute 'float16'` | Open3D 0.19 ne supporte pas float16 dans VoxelBlockGrid | `tsdf_fusion.py` → float32 |
| CUDA OOM à l'init TSDF | `block_count=50000` alloue ~4 GB, MAGICIAN occupe déjà le GPU | `tsdf_fusion.py` + `run_dry_run.py` → `use_gpu=False` |
| `RuntimeError: tensor size mismatch 116736 vs 307200` | Caméra réelle 480×640, MAGICIAN attend 256×456 | `magician_planning_tiago.py` → resize bilinear dans `process_real_frame` |
| `ZeroDivisionError` dans `scene_coverage` | gt_scene vide (pas de mesh GT) → division par 0 | `magician_planning_tiago.py` → `try/except ZeroDivisionError` |

## Règle critique

**Ne jamais modifier les fichiers MAGICIAN existants** (`macarons/`, `RaDe-GS/` sauf submodules à recompiler). Tous les patches passent par des fichiers créés dans `tiago_integration/`, `tiago_commandes/`, ou des wrappers racine.
