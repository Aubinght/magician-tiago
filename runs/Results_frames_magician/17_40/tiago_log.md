./data/bridge/real_memory/training/3/frames already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/3/occupancy already exists. The model will write new files over old files.
./data/bridge/real_memory/training/3/imgs already exists. The model will write new files over old files.
./data/bridge/real_memory/training/3/depths already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/4 already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/4/frames already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/4/occupancy already exists. The model will write new files over old files.
./data/bridge/real_memory/training/4/imgs already exists. The model will write new files over old files.
./data/bridge/real_memory/training/4/depths already exists. The model will write new frames over old frames.
[Errno 17] File exists: './data/bridge/real_memory/training/poses'
./data/eiffel/real_memory already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/0 already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/0/frames already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/0/occupancy already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/0/imgs already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/0/depths already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/1 already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/1/frames already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/1/occupancy already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/1/imgs already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/1/depths already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/2 already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/2/frames already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/2/occupancy already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/2/imgs already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/2/depths already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/3 already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/3/frames already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/3/occupancy already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/3/imgs already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/3/depths already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/4 already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/4/frames already exists. The model will write new frames over old frames.
./data/eiffel/real_memory/training/4/occupancy already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/4/imgs already exists. The model will write new files over old files.
./data/eiffel/real_memory/training/4/depths already exists. The model will write new frames over old frames.
[Errno 17] File exists: './data/eiffel/real_memory/training/poses'

Chargement de la scène tiago_room…
Start cam idx : tensor([2, 0, 1, 2, 0], device='cuda:0')
Camera pos: tensor([-1.6083, 11.9700,  8.4125], device='cuda:0'), view: tensor([0., 0.], device='cuda:0')
TSDFFusion initialisé (GPU=False, voxel=0.05 m)
[ScanLog] Reprise — 2 frames existantes dans output_real/scan_log.json
scan_log.json : /home/tiago/Bureau/Magician_for_tiago/output_real/scan_log.json

Output dir : /home/tiago/Bureau/Magician_for_tiago/output_real
n_poses    : 20
Mode interactif : confirmation avant chaque pose ([ENTRÉE]/[s]/[q])

!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
RAPPEL : si le robot vient d'être redémarré, recaler AMCL d'abord :
  python tiago_integration/room_scan_manual.py
  Scan> pose 0 0 0
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

Appuyer sur ENTRÉE pour lancer la boucle MAGICIAN… 

============================================================
MAGICIAN — boucle autonome sur TIAGo
============================================================

Scene scale computed: 59.17 (bbox: x=63.50, y=25.00, z=89.00)
[Maillon4] Capture initiale à la position de départ…
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK_OK: 0.224 0.049 1.247
[Maillon4] Frame initiale sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0000.pt
Processing pose 0...
/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/torch/nn/functional.py:4373: UserWarning: Default grid_sample and affine_grid behavior has changed to align_corners=False since 1.3.0. Please specify align_corners=True if the old behavior is desired. See the documentation of grid_sample for details.
  warnings.warn(
==========current coverage: 0.010416666666666666
historical: 0.0/0
Beam search remain: 20 steps
Beam search step 1/10
Top 9 beams from 9 candidates
Beam search step 2/10
Top 10 beams from 80 candidates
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
  MAGICIAN : ['-10.525', '11.970', '8.413', '0.000', '0.000']
  ROS      : x=0.66 m  y=-1.15 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.656 m, y=-1.154 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.656 m  y=-1.154 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.656 m, y=-1.154 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0162 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.805 -1.020 1.247
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 1 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0001.pt
historical: 0.0/0
Beam search remain: 19 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 80 candidates
Beam search step 5/10
Top 10 beams from 81 candidates
Beam search step 6/10
Top 10 beams from 75 candidates
Beam search step 7/10
Top 10 beams from 73 candidates
Beam search step 8/10
Top 10 beams from 73 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([0, 0, 1, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 1, 2, 0], device='cuda:0')
  MAGICIAN : ['-19.442', '11.970', '8.413', '0.000', '0.000']
  ROS      : x=0.66 m  y=-2.05 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.656 m, y=-2.045 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.656 m  y=-2.045 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.656 m, y=-2.045 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([0, 0, 1, 2, 0], device='cuda:0') — non marquée visitée, beam search tentera une autre pose.
historical: 16.0/17
Beam search remain: 19 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
Beam search step 5/10
Top 10 beams from 86 candidates
Beam search step 6/10
Top 10 beams from 86 candidates
Beam search step 7/10
Top 10 beams from 85 candidates
Beam search step 8/10
Top 10 beams from 86 candidates
Beam search step 9/10
Top 10 beams from 87 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([1, 0, 0, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 0, 2, 0], device='cuda:0')
  MAGICIAN : ['-10.525', '11.970', '-1.462', '0.000', '0.000']
  ROS      : x=-0.33 m  y=-1.15 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.331 m, y=-1.154 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.331 m  y=-1.154 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.331 m, y=-1.154 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([1, 0, 0, 2, 0], device='cuda:0') — non marquée visitée, beam search tentera une autre pose.
historical: 15.0/18
Beam search remain: 19 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 92 candidates
Beam search step 7/10
Top 10 beams from 91 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([1, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['-10.525', '11.970', '8.413', '0.000', '45.000']
  ROS      : x=0.78 m  y=-1.26 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=-1.255 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.782 m  y=-1.255 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=-1.255 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.813 -0.986 1.247
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 4 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0004.pt
historical: 958.0/6102
Beam search remain: 18 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 69 candidates
Beam search step 3/10
Top 10 beams from 97 candidates
Beam search step 4/10
Top 10 beams from 95 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 87 candidates
Beam search step 8/10
Top 10 beams from 82 candidates
Beam search step 9/10
Top 10 beams from 82 candidates
Beam search step 10/10
Top 10 beams from 81 candidates
move one step: pose_idx = tensor([2, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['-1.608', '11.970', '8.413', '0.000', '45.000']
  ROS      : x=0.78 m  y=-0.36 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=-0.363 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.782 m  y=-0.363 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=-0.363 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.840 -0.230 1.247
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 5 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0005.pt
==========current coverage: 0.041666666666666664
historical: 978.0/4823
Beam search remain: 17 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 62 candidates
Beam search step 3/10
Top 10 beams from 96 candidates
Beam search step 4/10
Top 10 beams from 95 candidates
Beam search step 5/10
Top 10 beams from 97 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 87 candidates
Beam search step 8/10
Top 10 beams from 87 candidates
Beam search step 9/10
Top 10 beams from 88 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([3, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '8.413', '0.000', '45.000']
  ROS      : x=0.78 m  y=0.53 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=0.528 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.782 m  y=0.528 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=0.528 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 1, 2, 1], device='cuda:0') — non marquée visitée, beam search tentera une autre pose.
historical: 1017.0/4911
Beam search remain: 17 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 62 candidates
Beam search step 3/10
Top 10 beams from 94 candidates
Beam search step 4/10
Top 10 beams from 96 candidates
Beam search step 5/10
Top 10 beams from 97 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 87 candidates
Beam search step 10/10
Top 10 beams from 87 candidates
move one step: pose_idx = tensor([3, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '8.413', '0.000', '45.000']
  ROS      : x=0.78 m  y=0.53 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=0.528 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.782 m  y=0.528 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=0.528 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 1, 2, 1], device='cuda:0') — non marquée visitée, beam search tentera une autre pose.
historical: 961.0/4593
Beam search remain: 17 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 62 candidates
Beam search step 3/10
Top 10 beams from 95 candidates
Beam search step 4/10
Top 10 beams from 93 candidates
Beam search step 5/10
Top 10 beams from 94 candidates
Beam search step 6/10
Top 10 beams from 88 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 88 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([3, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '8.413', '0.000', '45.000']
  ROS      : x=0.78 m  y=0.53 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=0.528 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.782 m  y=0.528 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=0.528 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 1, 2, 1], device='cuda:0') — non marquée visitée, beam search tentera une autre pose.
historical: 925.0/4634
Beam search remain: 17 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 62 candidates
Beam search step 3/10
Top 10 beams from 95 candidates
Beam search step 4/10
Top 10 beams from 94 candidates
Beam search step 5/10
Top 10 beams from 97 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 88 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([3, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '8.413', '0.000', '45.000']
  ROS      : x=0.78 m  y=0.53 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : s
[MAGICIAN] Pose tensor([3, 0, 1, 2, 1], device='cuda:0') passée (exclue pour ce run).
historical: 1021.0/4842
Beam search remain: 17 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 53 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
Beam search step 4/10
Top 10 beams from 95 candidates
Beam search step 5/10
Top 10 beams from 94 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 86 candidates
Beam search step 8/10
Top 10 beams from 85 candidates
Beam search step 9/10
Top 10 beams from 85 candidates
Beam search step 10/10
Top 10 beams from 85 candidates
move one step: pose_idx = tensor([2, 0, 0, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 0, 2, 1], device='cuda:0')
  MAGICIAN : ['-1.608', '11.970', '-1.462', '0.000', '45.000']
  ROS      : x=-0.21 m  y=-0.36 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.206 m, y=-0.363 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.206 m  y=-0.363 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.206 m, y=-0.363 m ...
  [ROS] NAVIGATE_RESULT:FAILED:2:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 0, 0, 2, 1], device='cuda:0') — non marquée visitée, beam search tentera une autre pose.
Processing pose 10...
==========current coverage: 0.041666666666666664
historical: 1055.0/4961
Beam search remain: 17 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 53 candidates
Beam search step 3/10
Top 10 beams from 92 candidates
Beam search step 4/10
Top 10 beams from 95 candidates
Beam search step 5/10
Top 10 beams from 94 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 87 candidates
Beam search step 8/10
Top 10 beams from 86 candidates
Beam search step 9/10
Top 10 beams from 86 candidates
Beam search step 10/10
Top 10 beams from 86 candidates
move one step: pose_idx = tensor([2, 0, 0, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 0, 2, 1], device='cuda:0')
  MAGICIAN : ['-1.608', '11.970', '-1.462', '0.000', '45.000']
  ROS      : x=-0.21 m  y=-0.36 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.206 m, y=-0.363 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.206 m  y=-0.363 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.206 m, y=-0.363 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.029 -0.234 1.247
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 11 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0011.pt
historical: 1166.0/5329
Beam search remain: 16 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 53 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 84 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 92 candidates
Beam search step 7/10
Top 10 beams from 92 candidates
Beam search step 8/10
Top 10 beams from 91 candidates
Beam search step 9/10
Top 10 beams from 91 candidates
Beam search step 10/10
Top 10 beams from 91 candidates
move one step: pose_idx = tensor([3, 0, 0, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 0, 2, 1], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '-1.462', '0.000', '45.000']
  ROS      : x=-0.21 m  y=0.53 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter :  
[MagicianBridge] Goal converti : TiagoGoal(x=-0.206 m, y=0.528 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.206 m  y=0.528 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.206 m, y=0.528 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 0, 2, 1], device='cuda:0') — non marquée visitée, beam search tentera une autre pose.
historical: 1228.0/5474
Beam search remain: 16 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 53 candidates
Beam search step 3/10
Top 10 beams from 85 candidates
Beam search step 4/10
Top 10 beams from 84 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 92 candidates
Beam search step 7/10
Top 10 beams from 93 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 93 candidates
Beam search step 10/10
Top 10 beams from 87 candidates
move one step: pose_idx = tensor([3, 0, 0, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 0, 2, 1], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '-1.462', '0.000', '45.000']
  ROS      : x=-0.21 m  y=0.53 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : s
[MAGICIAN] Pose tensor([3, 0, 0, 2, 1], device='cuda:0') passée (exclue pour ce run).
historical: 1343.0/5567
Beam search remain: 16 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 46 candidates
Beam search step 3/10
Top 10 beams from 85 candidates
Beam search step 4/10
Top 10 beams from 87 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
Beam search step 6/10
Top 10 beams from 88 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 93 candidates
Beam search step 10/10
Top 10 beams from 91 candidates
move one step: pose_idx = tensor([2, 1, 0, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 0, 2, 1], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '-1.462', '0.000', '45.000']
  ROS      : x=-0.21 m  y=-0.36 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.206 m, y=-0.363 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.206 m  y=-0.363 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.206 m, y=-0.363 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.030 -0.234 1.247
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 14 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0014.pt
historical: 788.0/3593
Beam search remain: 15 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 55 candidates
Beam search step 3/10
Top 10 beams from 85 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([3, 1, 0, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 0, 2, 1], device='cuda:0')
  MAGICIAN : ['7.308', '12.970', '-1.462', '0.000', '45.000']
  ROS      : x=-0.21 m  y=0.53 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : s
[MAGICIAN] Pose tensor([3, 1, 0, 2, 1], device='cuda:0') passée (exclue pour ce run).
==========current coverage: 0.0625
historical: 741.0/3541
Beam search remain: 15 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 48 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 87 candidates
Beam search step 7/10
Top 10 beams from 87 candidates
Beam search step 8/10
Top 10 beams from 87 candidates
Beam search step 9/10
Top 10 beams from 87 candidates
Beam search step 10/10
Top 10 beams from 87 candidates
move one step: pose_idx = tensor([2, 1, 0, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 0, 1, 1], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '-1.462', '-30.000', '45.000']
  ROS      : x=-0.21 m  y=-0.36 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.206 m, y=-0.363 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=-0.206 m  y=-0.363 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.206 m, y=-0.363 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.070 -0.269 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 16 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0016.pt
historical: 576.0/3106
Beam search remain: 14 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 54 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 85 candidates
Beam search step 5/10
Top 10 beams from 95 candidates
Beam search step 6/10
Top 10 beams from 100 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([2, 1, 1, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 1, 1, 1], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '8.413', '-30.000', '45.000']
  ROS      : x=0.78 m  y=-0.36 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=-0.363 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=0.782 m  y=-0.363 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=-0.363 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: 0.773 -0.248 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 17 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0017.pt
historical: 434.0/2110
Beam search remain: 13 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 68 candidates
Beam search step 3/10
Top 10 beams from 96 candidates
Beam search step 4/10
Top 10 beams from 100 candidates
Beam search step 5/10
Top 10 beams from 100 candidates
Beam search step 6/10
Top 10 beams from 100 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([2, 1, 1, 1, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 1, 1, 2], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '8.413', '-30.000', '90.000']
  ROS      : x=0.94 m  y=-0.35 m  θ=90°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.943 m, y=-0.346 m, θ=90.0°, head_tilt=30.0°)
[navigate_to] → x=0.943 m  y=-0.346 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.943 m, y=-0.346 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 0.788 -0.199 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 18 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0018.pt
historical: 752.0/7631
Beam search remain: 12 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 69 candidates
Beam search step 3/10
Top 10 beams from 99 candidates
Beam search step 4/10
Top 10 beams from 99 candidates
Beam search step 5/10
Top 10 beams from 100 candidates
Beam search step 6/10
Top 10 beams from 100 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([2, 1, 2, 1, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 2, 1, 2], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '18.288', '-30.000', '90.000']
  ROS      : x=1.93 m  y=-0.35 m  θ=90°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.930 m, y=-0.346 m, θ=90.0°, head_tilt=30.0°)
[navigate_to] → x=1.930 m  y=-0.346 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.930 m, y=-0.346 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: 1.771 -0.236 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 19 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0019.pt
historical: 1016.0/4196
Beam search remain: 11 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 98 candidates
Beam search step 4/10
Top 10 beams from 98 candidates
Beam search step 5/10
Top 10 beams from 100 candidates
Beam search step 6/10
Top 10 beams from 100 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([2, 1, 2, 1, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 2, 1, 3], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '18.288', '-30.000', '135.000']
  ROS      : x=2.03 m  y=-0.22 m  θ=135°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.031 m, y=-0.220 m, θ=135.0°, head_tilt=30.0°)
[navigate_to] → x=2.031 m  y=-0.220 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.031 m, y=-0.220 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 1.802 -0.200 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 20 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0020.pt
Processing pose 20...
Recomputing surface from TSDF…
==========current coverage: 0.11458333333333333
historical: 2168.0/13810
Beam search remain: 10 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 99 candidates
Beam search step 4/10
Top 10 beams from 100 candidates
Beam search step 5/10
Top 10 beams from 100 candidates
Beam search step 6/10
Top 10 beams from 100 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([2, 1, 2, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 2, 2, 3], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '18.288', '0.000', '135.000']
  ROS      : x=2.03 m  y=-0.22 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.031 m, y=-0.220 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=2.031 m  y=-0.220 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.031 m, y=-0.220 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0039 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.763 -0.163 1.248
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 21 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/frame_0021.pt
Coverage Evolution: [0.010416666666666666, 0.020833333333333332, 0.020833333333333332, 0.020833333333333332, 0.03125, 0.041666666666666664, 0.041666666666666664, 0.041666666666666664, 0.041666666666666664, 0.041666666666666664, 0.041666666666666664, 0.052083333333333336, 0.052083333333333336, 0.052083333333333336, 0.0625, 0.0625, 0.07291666666666667, 0.08333333333333333, 0.09375, 0.10416666666666667, 0.11458333333333333]

============================================================
MAGICIAN TERMINÉ
============================================================
  Poses visitées   : 12
  Points cloud     : 82871
  Couverture finale: 0.115

Résumé sauvegardé : output_real/real_run_summary.json

Fermeture connexion SSH…
Disconnected.
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ python tools/refusion_hires.py Results_frames_magician/scan_log.json
/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/requests/__init__.py:86: RequestsDependencyWarning: Unable to find acceptable character detection dependency (chardet or charset_normalizer).
  warnings.warn(

=== Re-fusion TSDF 2 cm ===
  14 frames dans le log — voxel=2 cm
  Backend : GPU
  frame 14/14 intégrée
  Nuage extrait : 71,272 points
[Open3D WARNING] Write Ply clamped color value to valid range
  Nuage sauvegardé : scan_final_hires_v02cm.ply

=== Mesh Poisson depth=10 ===
  Après nettoyage : 69,345 points
  Reconstruction Poisson (depth=10)...
  Mesh : 201,382 sommets, 399,499 triangles
[Open3D WARNING] Write Ply clamped color value to valid range
  Mesh sauvegardé  : scan_final_hires_v02cm_mesh.ply

  Ouverture visualiseur Open3D (fermer pour quitter)...
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ 