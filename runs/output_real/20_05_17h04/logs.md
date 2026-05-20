observation : il essayit d'aller à  -2.47 en y selon conveetion move_base, mais cetait hors de la scene puisque son y = 0 c'est à  1.95 metre du mur qui etait à sa droite.
identifier la source
sa position x=0 etait à 1.24 m du mur derriere lui, et a sa droite le mur est à 1.95m.

cause arret : Robot tomber dans un trou a perdu la notion des axes
 arrete manuel

 
 Dimensions pièce  : 6.45 m × 3.13 m × 10.3 m (X_mag × Y_mag × Z_mag)
  Axe convention    : ZX  (Z_mag→ROS x,  X_mag→ROS y)

  SCÈNE
    x_min           : [-4.5, 0.0, -1.24]  (m, × 10 en interne)
    x_max           : [1.95, 3.13, 9.06]
    Taille réelle   : 6.5m × 3.1m × 10.3m
    Grille          : 7 × 4 × 11 = 308 cellules
    Résolution cell : 0.05 (= 5 cm physique)

  CAMÉRA
    x_min           : [-4.0, 1.293, -0.74]  (m, × 10 en interne)
    x_max           : [1.45, 1.493, 8.56]
    Hauteur caméra  : 1.39 m ± 0.10 m
    Zone navigable  : 5.5m × 9.3m (marges: 0.5m)
    Grille          : 5 × 2 × 10 = 100 positions
    Angles          : 5 élev × 8 azim
    Total poses     : 4,000
    Start positions : [[3, 0, 1, 2, 0]]

  occupied_pose.pt  : 100 entrées, toutes False (libres)

  ⚠️  CONSTANTES À METTRE À JOUR AVEC TIAGo :
    ROOM_LENGTH_M, ROOM_WIDTH_M         ← dimensions physiques de la pièce
    CAMERA_HEIGHT_M                     ← tf echo /map /xtion_depth_optical_frame (z)
    START_POSITIONS                     ← position initiale TIAGo → indices grille
    AXIS_CONVENTION                     ← calibration physique (voir magician_bridge.py)
=================================================================

  Fichiers écrits dans : /home/tiago/Bureau/Magician_for_tiago/data/scenes/tiago_room
    settings.json
    occupied_pose.pt

(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ python tiago_integration/run_real.py   --host 10.68.0.1   --n_poses 500   --output_dir output_real/$(date +%d_%m_%Hh%M) --view
/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/requests/__init__.py:86: RequestsDependencyWarning: Unable to find acceptable character detection dependency (chardet or charset_normalizer).
  warnings.warn(

Connexion SSH → pal@10.68.0.1…
Connecting to 10.68.0.1...
Connected successfully.
Connecté.
cuda:0
|===========================================================================|
|                  PyTorch CUDA memory summary, device ID 0                 |
|---------------------------------------------------------------------------|
|            CUDA OOMs: 0            |        cudaMalloc retries: 0         |
|===========================================================================|
|        Metric         | Cur Usage  | Peak Usage | Tot Alloc  | Tot Freed  |
|---------------------------------------------------------------------------|
| Allocated memory      |      0 B   |      0 B   |      0 B   |      0 B   |
|       from large pool |      0 B   |      0 B   |      0 B   |      0 B   |
|       from small pool |      0 B   |      0 B   |      0 B   |      0 B   |
|---------------------------------------------------------------------------|
| Active memory         |      0 B   |      0 B   |      0 B   |      0 B   |
|       from large pool |      0 B   |      0 B   |      0 B   |      0 B   |
|       from small pool |      0 B   |      0 B   |      0 B   |      0 B   |
|---------------------------------------------------------------------------|
| Requested memory      |      0 B   |      0 B   |      0 B   |      0 B   |
|       from large pool |      0 B   |      0 B   |      0 B   |      0 B   |
|       from small pool |      0 B   |      0 B   |      0 B   |      0 B   |
|---------------------------------------------------------------------------|
| GPU reserved memory   |      0 B   |      0 B   |      0 B   |      0 B   |
|       from large pool |      0 B   |      0 B   |      0 B   |      0 B   |
|       from small pool |      0 B   |      0 B   |      0 B   |      0 B   |
|---------------------------------------------------------------------------|
| Non-releasable memory |      0 B   |      0 B   |      0 B   |      0 B   |
|       from large pool |      0 B   |      0 B   |      0 B   |      0 B   |
|      


============================================================
MAGICIAN — boucle autonome sur TIAGo
============================================================

[Open3D WARNING] The number of points is 0 when creating axis-aligned bounding box.
[LiveView] Fenêtre ouverte — se met à jour après chaque capture.
Scene scale computed: 66.27 (bbox: x=64.50, y=31.30, z=103.00)
[Maillon4] Capture initiale à la position de départ…
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK_OK: 0.213 0.074 1.392
[Maillon4] Frame initiale sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h04/frame_0000.pt
[LiveView] 37 points — pose initiale
Processing pose 0...
/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/torch/nn/functional.py:4373: UserWarning: Default grid_sample and affine_grid behavior has changed to align_corners=False since 1.3.0. Please specify align_corners=True if the old behavior is desired. See the documentation of grid_sample for details.
  warnings.warn(
==========current coverage: 0.01
historical: 0.0/0
Beam search remain: 500 steps
Beam search step 1/10
Top 9 beams from 9 candidates
Beam search step 2/10
Top 10 beams from 79 candidates
Beam search step 3/10
Top 10 beams from 97 candidates
Beam search step 4/10
Top 10 beams from 97 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 82 candidates
Beam search step 7/10
Top 10 beams from 81 candidates
Beam search step 8/10
Top 10 beams from 75 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([2, 0, 1, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 2, 0], device='cuda:0')
  MAGICIAN : ['-12.750', '13.430', '6.550', '0.000', '0.000']
  ROS      : x=0.47 m  y=-1.38 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.470 m, y=-1.376 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.470 m  y=-1.376 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.470 m, y=-1.376 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.621 -1.246 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 1 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h04/frame_0001.pt
[LiveView] 619 points — pose 1
historical: 0.0/0
Beam search remain: 499 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 71 candidates
Beam search step 3/10
Top 10 beams from 96 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
Beam search step 5/10
Top 10 beams from 82 candidates
Beam search step 6/10
Top 10 beams from 81 candidates
Beam search step 7/10
Top 10 beams from 75 candidates
Beam search step 8/10
Top 10 beams from 73 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([1, 0, 1, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 1, 2, 0], device='cuda:0')
  MAGICIAN : ['-23.650', '13.430', '6.550', '0.000', '0.000']
  ROS      : x=0.47 m  y=-2.47 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.470 m, y=-2.466 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.470 m  y=-2.466 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.470 m, y=-2.466 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([1, 0, 1, 2, 0], device='cuda:0') — blacklistée (idx + base (-23.65, 13.43, 0.0)).
historical: 0.0/0
Beam search remain: 499 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 58 candidates
Beam search step 3/10
Top 10 beams from 82 candidates
Beam search step 4/10
Top 10 beams from 81 candidates
Beam search step 5/10
Top 10 beams from 79 candidates
Beam search step 6/10
Top 10 beams from 77 candidates
Beam search step 7/10
Top 10 beams from 77 candidates
Beam search step 8/10
Top 10 beams from 77 candidates
Beam search step 9/10
Top 10 beams from 77 candidates
Beam search step 10/10
Top 10 beams from 77 candidates
move one step: pose_idx = tensor([2, 0, 0, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 0, 2, 0], device='cuda:0')
  MAGICIAN : ['-12.750', '13.430', '-2.750', '0.000', '0.000']
  ROS      : x=-0.46 m  y=-1.38 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.460 m, y=-1.376 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.460 m  y=-1.376 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.460 m, y=-1.376 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 0, 0, 2, 0], device='cuda:0') — blacklistée (idx + base (-12.75, 13.43, 0.0)).
historical: 0.0/0
Beam search remain: 499 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 27 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
Beam search step 4/10
Top 10 beams from 90 candidates
Beam search step 5/10
Top 10 beams from 87 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 77 candidates
Beam search step 8/10
Top 10 beams from 71 candidates
Beam search step 9/10
Top 10 beams from 69 candidates
Beam search step 10/10
Top 10 beams from 69 candidates
move one step: pose_idx = tensor([2, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['-12.750', '13.430', '6.550', '0.000', '45.000']
  ROS      : x=0.60 m  y=-1.48 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.596 m, y=-1.478 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.596 m  y=-1.478 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.596 m, y=-1.478 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.671 -1.197 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 2 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h04/frame_0002.pt
[LiveView] 3,792 points — pose 2
historical: 44.0/632
Beam search remain: 498 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 65 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 92 candidates
Beam search step 5/10
Top 10 beams from 93 candidates
Beam search step 6/10
Top 10 beams from 88 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 89 candidates
Beam search step 9/10
Top 10 beams from 97 candidates
Beam search step 10/10
Top 10 beams from 94 candidates
move one step: pose_idx = tensor([2, 0, 1, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 1, 1], device='cuda:0')
  MAGICIAN : ['-12.750', '13.430', '6.550', '-30.000', '45.000']
  ROS      : x=0.60 m  y=-1.48 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.596 m, y=-1.478 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=0.596 m  y=-1.478 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.596 m, y=-1.478 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 0, 1, 1, 1], device='cuda:0') — blacklistée (idx + base (-12.75, 13.43, 45.0)).
historical: 52.0/642
Beam search remain: 498 steps
Beam search step 1/10
Top 4 beams from 4 candidates
Beam search step 2/10
Top 10 beams from 34 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
Beam search step 6/10
Top 10 beams from 89 candidates
Beam search step 7/10
Top 10 beams from 87 candidates
Beam search step 8/10
Top 10 beams from 85 candidates
Beam search step 9/10
Top 10 beams from 83 candidates
Beam search step 10/10
Top 10 beams from 83 candidates
move one step: pose_idx = tensor([1, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['-23.650', '13.430', '6.550', '0.000', '45.000']
  ROS      : x=0.60 m  y=-2.57 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.596 m, y=-2.568 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.596 m  y=-2.568 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.596 m, y=-2.568 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([1, 0, 1, 2, 1], device='cuda:0') — blacklistée (idx + base (-23.65, 13.43, 45.0)).
historical: 38.0/657
Beam search remain: 498 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 26 candidates
Beam search step 3/10
Top 10 beams from 88 candidates
Beam search step 4/10
Top 10 beams from 91 candidates
Beam search step 5/10
Top 10 beams from 93 candidates
Beam search step 6/10
Top 10 beams from 99 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 99 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 99 candidates
move one step: pose_idx = tensor([2, 0, 1, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 2, 2], device='cuda:0')
  MAGICIAN : ['-12.750', '13.430', '6.550', '0.000', '90.000']
  ROS      : x=0.76 m  y=-1.46 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.756 m, y=-1.460 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=0.756 m  y=-1.460 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.756 m, y=-1.460 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.613 -1.231 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 3 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h04/frame_0003.pt
[LiveView] 14,401 points — pose 3
historical: 195.0/924
Beam search remain: 497 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 66 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 81 candidates
Beam search step 5/10
Top 10 beams from 78 candidates
Beam search step 6/10
Top 10 beams from 78 candidates
Beam search step 7/10
Top 10 beams from 78 candidates
Beam search step 8/10
Top 10 beams from 76 candidates
Beam search step 9/10
Top 10 beams from 76 candidates
Beam search step 10/10
Top 10 beams from 76 candidates
move one step: pose_idx = tensor([2, 0, 0, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 0, 2, 2], device='cuda:0')
  MAGICIAN : ['-12.750', '13.430', '-2.750', '0.000', '90.000']
  ROS      : x=-0.17 m  y=-1.46 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : q
[MAGICIAN] Arrêt demandé par l'utilisateur.
Coverage Evolution: [0.01, 0.02, 0.02, 0.02, 0.03, 0.03, 0.03, 0.04]

============================================================
MAGICIAN TERMINÉ
============================================================
  Poses visitées   : 4
  Points cloud     : 15523
  Couverture finale: 0.040

Résumé sauvegardé : output_real/20_05_17h04/real_run_summary.json
