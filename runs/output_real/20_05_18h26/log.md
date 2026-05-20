erreur : le goto mauel a fonctionne mais fait planter magician ensuite
imensions pièce  : 6.45 m × 3.13 m × 10.3 m (X_mag × Y_mag × Z_mag)
  Axe convention    : ZX  (Z_mag→ROS x,  X_mag→ROS y)

  SCÈNE
    x_min           : [-4.05, 0.0, -5.05]  (m, × 10 en interne)
    x_max           : [2.4, 3.13, 5.25]
    Taille réelle   : 6.4m × 3.1m × 10.3m
    Grille          : 7 × 4 × 11 = 308 cellules
    Résolution cell : 0.05 (= 5 cm physique)

  CAMÉRA
    x_min           : [-3.55, 1.293, -4.55]  (m, × 10 en interne)
    x_max           : [1.9, 1.493, 4.75]
    Hauteur caméra  : 1.39 m ± 0.10 m
    Zone navigable  : 5.4m × 9.3m (marges: 0.5m)
    Grille          : 5 × 2 × 10 = 100 positions
    Angles          : 5 élev × 8 azim
    Total poses     : 4,000
    Start positions : [[3, 0, 4, 2, 0]]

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

(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ python tiago_integration/run_real.py   --host 10.68.0.1   --n_poses 500   --output_dir output_real/$(date +%d_%m_%Hh%M)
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
|       from small pool |      0 B   |      0 B   |      0 B   |      0 B   |
|---------------------------------------------------------------------------|
| Allocations           |       0    |       0    |       0    |       0    |
|       from large pool |       0    |       0    |       0    |       0    |
|       from small pool |       0    |       0    |       0    |       0    |
|---------------------------------------------------------------------------|
| Active allocs         |       0    |       0    |       0    |       0    |
|       from large pool |       0    |       0    |       0    |       0    |
|       from small pool |       0    |       0    |       0    |       0    |
|---------------------------------------------------------------------------|
| GPU reserved segments |       0    |       0    |       0    |       0    |
|       from large pool |       0    |       0    |       0    |       0    |
|       from small pool |       0    |       0    |       0    |       0    |
|---------------------------------------------------------------------------|
| Non-releasable allocs |       0    |       0    |       0    |       0    |
|       from large pool |       0    |       0    |       0    |       0    |
|       from small pool |       0    |       0    |       0    |       0    |
|---------------------------------------------------------------------------|
| Oversize allocations  |       0    |       0    |       0    |       0    |
|---------------------------------------------------------------------------|
| Oversize GPU segments |       0    |       0    |       0    |       0    |
|===========================================================================|


Device : cuda:0

Chargement du modèle MAGICIAN…

The following scenes will be used to test the model:
/home/tiago/Bureau/Magician_for_tiago/macarons/utility/CustomDataset.py:360: FutureWarning: You are using `torch.load` with `weights_only=False` (the current default value), which uses the default pickle module implicitly. It is possible to construct malicious pickle data which will execute arbitrary code during unpickling (See https://github.com/pytorch/pytorch/blob/main/SECURITY.md#untrusted-models for more details). In a future release, the default value for `weights_only` will be flipped to `True`. This limits the functions that could be executed during unpickling. Arbitrary objects will no longer be allowed to be loaded via this mode unless they are explicitly allowlisted by the user via `torch.serialization.add_safe_globals`. We recommend you start setting `weights_only=True` for any use case where you don't have full control of the loaded file. Please open an issue on GitHub for any issues related to this experimental feature.
  occupied_pose = torch.load(os.path.join(scene_path, 'occupied_pose.pt'), map_location=torch.device('cpu'))
bridge
eiffel

Creating model...
Creating depth model...

Creating occupancy model...
Offset set to True.

Creating visibility model...
Use sigmoid in model.

Loading pretrained weights...
/home/tiago/Bureau/Magician_for_tiago/macarons/utility/macarons_utils.py:330: FutureWarning: You are using `torch.load` with `weights_only=False` (the current default value), which uses the default pickle module implicitly. It is possible to construct malicious pickle data which will execute arbitrary code during unpickling (See https://github.com/pytorch/pytorch/blob/main/SECURITY.md#untrusted-models for more details). In a future release, the default value for `weights_only` will be flipped to `True`. This limits the functions that could be executed during unpickling. Arbitrary objects will no longer be allowed to be loaded via this mode unless they are explicitly allowlisted by the user via `torch.serialization.add_safe_globals`. We recommend you start setting `weights_only=True` for any use case where you don't have full control of the loaded file. Please open an issue on GitHub for any issues related to this experimental feature.
  macarons.load_state_dict(torch.load(os.path.join(weights_dir_path, pretrained_model_path),

Model name: /home/tiago/Bureau/Magician_for_tiago/weights/macarons/trained_macarons.pth

The model has 18.072549 trainable parameters.
It has been trained for 42 epochs.
The loss was: 0.46779443359375 0.3508458251953125
2 additional frames are used for depth prediction.

Using memory folders real_memory
./data/bridge/real_memory already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/0 already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/0/frames already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/0/occupancy already exists. The model will write new files over old files.
./data/bridge/real_memory/training/0/imgs already exists. The model will write new files over old files.
./data/bridge/real_memory/training/0/depths already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/1 already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/1/frames already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/1/occupancy already exists. The model will write new files over old files.
./data/bridge/real_memory/training/1/imgs already exists. The model will write new files over old files.
./data/bridge/real_memory/training/1/depths already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/2 already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/2/frames already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/2/occupancy already exists. The model will write new files over old files.
./data/bridge/real_memory/training/2/imgs already exists. The model will write new files over old files.
./data/bridge/real_memory/training/2/depths already exists. The model will write new frames over old frames.
./data/bridge/real_memory/training/3 already exists. The model will write new frames over old frames.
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
Start cam idx : tensor([3, 0, 4, 2, 0], device='cuda:0')
Camera pos: tensor([ 2.6500, 13.4300, -3.6500], device='cuda:0'), view: tensor([0., 0.], device='cuda:0')
TSDFFusion initialisé (GPU=False, voxel=0.05 m)
scan_log.json : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h26/scan_log.json

Output dir : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h26
n_poses    : 500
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

Scene scale computed: 66.27 (bbox: x=64.50, y=31.30, z=103.00)
[Maillon4] Capture initiale à la position de départ…
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=0.0000)
[capture_fk] FK_OK: 0.208 0.057 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame initiale sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h26/frame_0000.pt
Processing pose 0...
/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/torch/nn/functional.py:4373: UserWarning: Default grid_sample and affine_grid behavior has changed to align_corners=False since 1.3.0. Please specify align_corners=True if the old behavior is desired. See the documentation of grid_sample for details.
  warnings.warn(
==========current coverage: 0.01
historical: 16.0/19
Beam search remain: 500 steps
Beam search step 1/10
Top 9 beams from 9 candidates
Beam search step 2/10
Top 10 beams from 80 candidates
Beam search step 3/10
Top 10 beams from 96 candidates
Beam search step 4/10
Top 10 beams from 96 candidates
Beam search step 5/10
Top 10 beams from 96 candidates
Beam search step 6/10
Top 10 beams from 99 candidates
Beam search step 7/10
Top 10 beams from 99 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([3, 0, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['2.650', '13.430', '-12.950', '0.000', '0.000']
  ROS      : x=-1.48 m  y=0.16 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.480 m, y=0.164 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.480 m  y=0.164 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.480 m, y=0.164 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0162 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.192 0.155 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 1 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h26/frame_0001.pt
historical: 22.0/26
Beam search remain: 499 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 71 candidates
Beam search step 3/10
Top 10 beams from 92 candidates
Beam search step 4/10
Top 10 beams from 91 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([4, 0, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([4, 0, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['13.550', '13.430', '-12.950', '0.000', '0.000']
  ROS      : x=-1.48 m  y=1.25 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.480 m, y=1.254 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.480 m  y=1.254 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.480 m, y=1.254 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([4, 0, 3, 2, 0], device='cuda:0') — blacklistée (idx + base (13.55, 13.43, 0.0)).
historical: 22.0/25
Beam search remain: 499 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 60 candidates
Beam search step 3/10
Top 10 beams from 93 candidates
Beam search step 4/10
Top 10 beams from 93 candidates
Beam search step 5/10
Top 10 beams from 92 candidates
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
move one step: pose_idx = tensor([3, 1, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['2.650', '14.430', '-12.950', '0.000', '0.000']
  ROS      : x=-1.48 m  y=0.16 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.480 m, y=0.164 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.480 m  y=0.164 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.480 m, y=0.164 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0162 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.192 0.155 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 2 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h26/frame_0002.pt
historical: 0.0/0
Beam search remain: 498 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 69 candidates
Beam search step 3/10
Top 10 beams from 98 candidates
Beam search step 4/10
Top 10 beams from 98 candidates
Beam search step 5/10
Top 10 beams from 91 candidates
Beam search step 6/10
Top 10 beams from 91 candidates
Beam search step 7/10
Top 10 beams from 91 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 82 candidates
Beam search step 10/10
Top 10 beams from 81 candidates
move one step: pose_idx = tensor([2, 1, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-12.950', '0.000', '0.000']
  ROS      : x=-1.48 m  y=-0.93 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.480 m, y=-0.926 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.480 m  y=-0.926 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.480 m, y=-0.926 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.250 -0.784 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 3 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h26/frame_0003.pt
historical: 29.0/29
Beam search remain: 497 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 71 candidates
Beam search step 3/10
Top 10 beams from 97 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([1, 1, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 1, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['-19.150', '14.430', '-12.950', '0.000', '0.000']
  ROS      : x=-1.48 m  y=-2.02 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : g 1.48 -0.93 90

[MANUAL] Navigation → x=1.48 m  y=-0.93 m  θ=90.0°
[navigate_to] → x=1.480 m  y=-0.930 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.480 m, y=-0.930 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=0.0000)
[capture_fk] FK_OK: 1.339 -0.728 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[MANUAL] Frame sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h26/frame_0004.pt
[MANUAL] Pose MAGICIAN la plus proche : idx=0  (dist inf u.)

Fermeture connexion SSH…
Disconnected.
Traceback (most recent call last):
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 569, in <module>
    main()
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 431, in main
    results = compute_magician_trajectory_tiago(
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/__init__.py", line 48, in compute_magician_trajectory_tiago
    return _impl(*args, **kwargs)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/magician_planning_tiago.py", line 866, in compute_magician_trajectory_tiago
    camera.update_camera(_manual_idx)
  File "/home/tiago/Bureau/Magician_for_tiago/macarons/utility/macarons_utils.py", line 4026, in update_camera
    self.cam_idx_history = torch.vstack((self.cam_idx_history, new_cam_index))
TypeError: expected Tensor as element 1 in argument 0, but got int
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ 