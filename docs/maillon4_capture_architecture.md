# Maillon 4 — Architecture capture réelle dans la boucle MAGICIAN

> Archivé depuis NOTES.md § 4b (2026-05-21). Schéma boucle + résumé → NOTES.md.

## Modules et rôles

| Module | Classe / Fonction | Rôle |
|---|---|---|
| `capture_provider.py` | `CaptureResult` | TypedDict : translation, quaternion, rgb_path, depth_path, head_joints, pose_source |
| `capture_provider.py` | `CaptureFn` | Protocol (callable) que doit respecter tout provider |
| `capture_provider.py` | `CameraIntrinsics` | Dataclass intrinsèques Orbbec Astra S (fx=521.82, fy=521.83, cx=331.75, cy=236.73) |
| `capture_provider.py` | `RobotCaptureProvider` | Production : wraps `capture_rgbd_with_pose_fk()` |
| `capture_provider.py` | `ScanLogCaptureProvider` | Dry run : replay séquentiel depuis `scan_log.json` |
| `frame_integration.py` | `integrate_capture()` | CaptureResult → `TSDFFusion.integrate()` + `png_depth_to_pt()` → .pt path |
| `testing.py` | `FakeNavigationBridge` | Test double : `execute_goal()` retourne True sans SSH, expose `last_goal` |
| `rtabmap_pose.py` | `get_pytorch3d_RT(device)` | Extrait R (1,3,3) et T (1,3) en convention PyTorch3D depuis translation+quaternion |

## Convention PyTorch3D pour R, T

PyTorch3D utilise la convention row-vector : `X_view = X_world @ R + T`.
Donc `R = R_wc` (rotation caméra→monde = `cam_in_world[:3,:3]`) et `T = extrinsic[:3,3]` (= `–R_cw @ position_monde`).

```python
cam_in_world = pose_to_matrix(translation, quaternion)
extrinsic    = invert_transform(cam_in_world)
R_pytorch3d  = cam_in_world[:3, :3]   # R_wc
T_pytorch3d  = extrinsic[:3, 3]       # –R_cw @ t_world
```

## État de validation (2026-05-19)

**Validé :** conversion PNG→.pt, boucle capture complète, resize 480×640→256×456, beam search sur données réelles, goals dans le bon espace de coordonnées.

**Non validé (nécessite le robot réel) :** cohérence géographique des goals, qualité poses R/T, comportement sur obstacle.

## Coverage metric

Sans mesh GT : `current_cov = n_poses_visitées / total_poses_grille` — proxy mécanique, pas une mesure de volume 3D.
