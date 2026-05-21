# Bridge MAGICIAN–TIAGo — Détails techniques

> Archivé depuis NOTES.md § 4 (2026-05-21). Formule Maillon 2 + last_goal → NOTES.md.

## `head_capture_context(client, tilt_rad, pan_rad=0.0)` — context manager

Séquence atomique : disable head_manager → set_head_tilt → capture → retour neutre → restart.

```python
with head_capture_context(client, tilt_rad):
    result = capture_and_integrate(...)
```

Étapes internes :
1. `_pal_startup_call(client, "stop", "head_manager")` — désactive via rosservice call
2. `set_head_tilt(tilt_rad)` — commande la tête
3. `yield` — capture
4. `[finally]` `set_head_tilt(0.0)` → tête revient à 0°, puis `_pal_startup_call(..., "start", ...)`

Utilisé dans `room_scan_manual.py` (navigate_and_capture + navigate_and_capture_safe) et `RobotCaptureProvider.__call__()`.

**Pourquoi disable/restart head_manager :** le head_manager combat `set_head_tilt` en temps réel. Sans disable, la tête est recalée en permanence → angle jamais atteint → gate de stabilisation de `capture_rgbd_with_pose_fk()` ne se ferme jamais.
