REMARQUE : les axes de tiago ont changé en cours de route on ne sais pas pourquoi.

e (défaut 17 °/s)
  stop                                          — ARRÊT D'URGENCE : stoppe immédiatement

  --- Capture ---
  capture                                       — capture à la position courante et intègre dans le TSDF

  --- Navigation autonome (navigue + capture automatique) ---
  go  <x> <y> [theta_deg] [head_tilt_deg]      — navigue vers (x, y, θ°), incline la tête puis capture
  gos <x> <y> [theta_deg] [dist_m] [tilt_deg]  — idem go, avec détection de collision
                                                   (annule si obstacle < dist_m, défaut 0.15 m)

  --- Carte / localisation ---
  pose <x> <y> [theta_deg]                     — recale la position AMCL sur la carte (sans bouger)
  where                                         — affiche la position courante dans la carte

  --- Diagnostic / outillage ---
  diag                                          — diagnostic ROS : nœuds actifs + logs WARN/ERROR (3 s)
  services                                      — liste les services/nœuds ROS liés à head/gaze/neck/safety
  recover                                       — réinitialise les contrôleurs moteurs (torso, arm…)
  icp [on|off]                                  — active/désactive le raffinement Colored ICP entre captures
  save [fichier.ply]                            — sauvegarde le nuage coloré final
  view                                          — ouvre la visu Open3D interactive
  status                                        — statistiques et qualité du dernier merge
  help                                          — cette aide
  quit | exit                                   — quitter proprement

Notes :
  fwd/bwd/turn déplacent le robot sans capturer — tapez 'capture' quand la position vous convient.
  Coordonnées go/gos : x, y en mètres dans le frame ROS 'map', theta en degrés.
  head_tilt_deg : 0 = neutre, positif = vers le haut (convention head_2_joint TIAGo natif).

  TIAGo connecté. Commencer par 'capture' ou 'go <x> <y>'.

Scan> where
[Scanner] Lecture de la pose (TF /map → /base_footprint)...
Executing: timeout 6 python3 /tmp/tiago_pose_scan.py

  Position dans 'map' :
    x       = 0.0106 m
    y       = 0.0103 m
    yaw     = 0.05°

Scan> go -1 0 0
[Scanner] Navigation → x=-1.00 m  y=0.00 m  θ=0.0°  tête=0.0°
[navigate_to] → x=-1.000 m  y=0.000 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
^CDisconnected.
Traceback (most recent call last):
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/room_scan_manual.py", line 1212, in <module>
    main()
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/room_scan_manual.py", line 1196, in main
    run_repl(scanner)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/room_scan_manual.py", line 894, in run_repl
    scanner.navigate_and_capture(x, y, theta, head_tilt)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/room_scan_manual.py", line 580, in navigate_and_capture
    ok = navigate_to(self.client, x, y, theta_rad)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_commandes/magician_bridge.py", line 344, in navigate_to
    out, err = client.execute_command(run_cmd)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_commandes/telecommande/client.py", line 43, in execute_command
    exit_status = stdout.channel.recv_exit_status()
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/paramiko/channel.py", line 400, in recv_exit_status
    self.status_event.wait()
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/threading.py", line 581, in wait
    signaled = self._cond.wait(timeout)
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/threading.py", line 312, in wait
    waiter.acquire()
KeyboardInterrupt

(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ where
where : commande introuvable
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ conda activate cloudspace
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ where
where : commande introuvable
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ ^[[200~python tiago_integration/room_settings_generator.py~
python : commande introuvable
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ python tiago_integration/room_settings_generator.py

=================================================================
tiago_room/settings.json  — résumé
=================================================================
  Dimensions pièce  : 7.43 m × 3.13 m × 9.86 m (X_mag × Y_mag × Z_mag)
  Axe convention    : ZX  (Z_mag→ROS x,  X_mag→ROS y)

  SCÈNE
    x_min           : [-5.8, 0.0, -8.23]  (m, × 10 en interne)
    x_max           : [1.63, 3.13, 1.63]
    Taille réelle   : 7.4m × 3.1m × 9.9m
    Grille          : 8 × 4 × 10 = 320 cellules
    Résolution cell : 0.05 (= 5 cm physique)

  CAMÉRA
    x_min           : [-5.3, 1.2923, -7.73]  (m, × 10 en interne)
    x_max           : [1.13, 1.4923, 1.13]
    Hauteur caméra  : 1.39 m ± 0.10 m
    Zone navigable  : 6.4m × 8.9m (marges: 0.5m)
    Grille          : 22 × 2 × 29 = 1276 positions
    Angles          : 5 élev × 8 azim
    Total poses     : 51,040
    Start positions : [[17, 0, 24, 2, 0]]

  occupied_pose.pt  : 1276 entrées, toutes False (libres)

  ⚠️  CONSTANTES À METTRE À JOUR AVEC TIAGo :
    ROOM_LENGTH_M, ROOM_WIDTH_M         ← dimensions physiques de la pièce
    CAMERA_HEIGHT_M                     ← tf echo /map /xtion_depth_optical_frame (z)
    START_POSITIONS                     ← position initiale TIAGo → indices grille
    AXIS_CONVENTION                     ← calibration physique (voir magician_bridge.py)
=================================================================

  Fichiers écrits dans : /home/tiago/Bureau/Magician_for_tiago/data/scenes/tiago_room
    settings.json
    occupied_pose.pt

(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ where
where : commande introuvable
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ conda activate cloudspace
python tiago_integration/room_scan_manual.py --host 10.68.0.1
/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/requests/__init__.py:86: RequestsDependencyWarning: Unable to find acceptable character detection dependency (chardet or charset_normalizer).
  warnings.warn(
Connecting to 10.68.0.1...
Connected successfully.
[Scanner] Récupération des intrinsèques caméra via ROS...
Executing: python3 /tmp/tiago_caminfo_scan.py
  {'width': 640, 'height': 480, 'fx': 521.8152241764515, 'fy': 521.8299521899473, 'cx': 331.7528174538188, 'cy': 236.7299605820521}
[Scanner] TSDF initialisé — voxel=2 cm  backend=GPU (CUDA)  profondeur_max=6.0 m
[Scanner] Fichiers sauvegardés dans : /home/tiago/Bureau/Magician_for_tiago/output_scan

Commandes disponibles :

  --- Déplacement direct (sans capture automatique) ---
  fwd <dist_m> [speed_m/s]                     — avance en ligne droite (défaut 0.1 m/s)
  bwd <dist_m> [speed_m/s]                     — recule en ligne droite (défaut 0.1 m/s)
  turn <angle_deg> [speed_deg/s]               — tourne sur place : + = gauche, - = droite (défaut 17 °/s)
  stop                                          — ARRÊT D'URGENCE : stoppe immédiatement

  --- Capture ---
  capture                                       — capture à la position courante et intègre dans le TSDF

  --- Navigation autonome (navigue + capture automatique) ---
  go  <x> <y> [theta_deg] [head_tilt_deg]      — navigue vers (x, y, θ°), incline la tête puis capture
  gos <x> <y> [theta_deg] [dist_m] [tilt_deg]  — idem go, avec détection de collision
                                                   (annule si obstacle < dist_m, défaut 0.15 m)

  --- Carte / localisation ---
  pose <x> <y> [theta_deg]                     — recale la position AMCL sur la carte (sans bouger)
  where                                         — affiche la position courante dans la carte

  --- Diagnostic / outillage ---
  diag                                          — diagnostic ROS : nœuds actifs + logs WARN/ERROR (3 s)
  services                                      — liste les services/nœuds ROS liés à head/gaze/neck/safety
  recover                                       — réinitialise les contrôleurs moteurs (torso, arm…)
  icp [on|off]                                  — active/désactive le raffinement Colored ICP entre captures
  save [fichier.ply]                            — sauvegarde le nuage coloré final
  view                                          — ouvre la visu Open3D interactive
  status                                        — statistiques et qualité du dernier merge
  help                                          — cette aide
  quit | exit                                   — quitter proprement

Notes :
  fwd/bwd/turn déplacent le robot sans capturer — tapez 'capture' quand la position vous convient.
  Coordonnées go/gos : x, y en mètres dans le frame ROS 'map', theta en degrés.
  head_tilt_deg : 0 = neutre, positif = vers le haut (convention head_2_joint TIAGo natif).

  TIAGo connecté. Commencer par 'capture' ou 'go <x> <y>'.

Scan> pose 0 0 0
Executing: python3 /tmp/tiago_setpose_cmd.py
Scan> where
[Scanner] Lecture de la pose (TF /map → /base_footprint)...
Executing: timeout 6 python3 /tmp/tiago_pose_scan.py

  Position dans 'map' :
    x       = 0.0011 m
    y       = 0.0084 m
    yaw     = 0.34°

Scan> ^C
[Scanner] Aucune capture — rien à sauvegarder.
Disconnected.
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ python tiago_integration/run_real.py   --host 10.68.0.1   -c configs/test/test_tiago_room_config.json   --n_poses 500   --save_tsdf_every 3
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
Start cam idx : tensor([17,  0, 24,  2,  0], device='cuda:0')
Camera pos: tensor([-1.8523, 13.4230, -2.4483], device='cuda:0'), view: tensor([0., 0.], device='cuda:0')
TSDFFusion initialisé (GPU=False, voxel=0.05 m)
scan_log.json : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/scan_log.json

Output dir : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38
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

Scene scale computed: 68.07 (bbox: x=74.30, y=31.30, z=98.60)
[Maillon4] Capture initiale à la position de départ…
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0162 rad (commande=0.0000)
[capture_fk] FK_OK: 0.220 0.078 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame initiale sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0000.pt
Processing pose 0...
/home/tiago/miniforge/envs/cloudspace/lib/python3.9/site-packages/torch/nn/functional.py:4373: UserWarning: Default grid_sample and affine_grid behavior has changed to align_corners=False since 1.3.0. Please specify align_corners=True if the old behavior is desired. See the documentation of grid_sample for details.
  warnings.warn(
==========current coverage: 0.0007836990595611285
historical: 153.0/371
[ImagGauss] step 0000 — 371 pts | opc_moy=0.522 | unseen=218/371 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0000.ply
Beam search remain: 500 steps
Beam search step 1/10
Top 9 beams from 9 candidates
Beam search step 2/10
Top 10 beams from 72 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 90 candidates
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
move one step: pose_idx = tensor([17,  0, 23,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([17,  0, 23,  2,  0], device='cuda:0')
  MAGICIAN : ['-1.852', '13.423', '-5.503', '0.000', '0.000']
  ROS      : x=-0.74 m  y=-0.29 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.736 m, y=-0.287 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.736 m  y=-0.287 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.736 m, y=-0.287 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.493 -0.143 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 1 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0001.pt
historical: 457.0/2041
[ImagGauss] step 0001 — 2041 pts | opc_moy=0.553 | unseen=1584/2041 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0001.ply
Beam search remain: 499 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 64 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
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
move one step: pose_idx = tensor([17,  0, 22,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([17,  0, 22,  2,  0], device='cuda:0')
  MAGICIAN : ['-1.852', '13.423', '-8.559', '0.000', '0.000']
  ROS      : x=-1.04 m  y=-0.29 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.041 m, y=-0.287 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.041 m  y=-0.287 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.041 m, y=-0.287 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.751 -0.167 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 2 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0002.pt
historical: 640.0/2901
[ImagGauss] step 0002 — 2901 pts | opc_moy=0.576 | unseen=2261/2901 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0002.ply
Beam search remain: 498 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 64 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 90 candidates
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
move one step: pose_idx = tensor([17,  0, 21,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([17,  0, 21,  2,  0], device='cuda:0')
  MAGICIAN : ['-1.852', '13.423', '-11.614', '0.000', '0.000']
  ROS      : x=-1.35 m  y=-0.29 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.347 m, y=-0.287 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.347 m  y=-0.287 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.347 m, y=-0.287 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.066 -0.174 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 3 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0003.pt
[TSDF snap] 2337 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/tsdf_snapshots/tsdf_step_0003.ply
historical: 1147.0/7429
[ImagGauss] step 0003 — 7429 pts | opc_moy=0.619 | unseen=6282/7429 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0003.ply
Beam search remain: 497 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 64 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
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
move one step: pose_idx = tensor([17,  0, 20,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([17,  0, 20,  2,  0], device='cuda:0')
  MAGICIAN : ['-1.852', '13.423', '-14.669', '0.000', '0.000']
  ROS      : x=-1.65 m  y=-0.29 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.652 m, y=-0.287 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.652 m  y=-0.287 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.652 m, y=-0.287 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.363 -0.199 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 4 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0004.pt
historical: 1423.0/8062
[ImagGauss] step 0004 — 8062 pts | opc_moy=0.625 | unseen=6639/8062 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0004.ply
Beam search remain: 496 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 64 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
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
move one step: pose_idx = tensor([17,  0, 19,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([17,  0, 19,  2,  0], device='cuda:0')
  MAGICIAN : ['-1.852', '13.423', '-17.724', '0.000', '0.000']
  ROS      : x=-1.96 m  y=-0.29 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.958 m, y=-0.287 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.958 m  y=-0.287 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.958 m, y=-0.287 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.660 -0.251 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 5 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0005.pt
==========current coverage: 0.004702194357366771
historical: 1433.0/7288
[ImagGauss] step 0005 — 7288 pts | opc_moy=0.614 | unseen=5855/7288 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0005.ply
Beam search remain: 495 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 64 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 88 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([16,  0, 19,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  0, 19,  2,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '13.423', '-17.724', '0.000', '0.000']
  ROS      : x=-1.96 m  y=-0.58 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.958 m, y=-0.579 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.958 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.958 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.728 -0.447 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 6 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0006.pt
[TSDF snap] 9413 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/tsdf_snapshots/tsdf_step_0006.ply
historical: 1506.0/7359
[ImagGauss] step 0006 — 7359 pts | opc_moy=0.612 | unseen=5853/7359 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0006.ply
Beam search remain: 494 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 89 candidates
Beam search step 4/10
Top 10 beams from 87 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 89 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 89 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([16,  0, 18,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  0, 18,  2,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '13.423', '-20.779', '0.000', '0.000']
  ROS      : x=-2.26 m  y=-0.58 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.263 m, y=-0.579 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-2.263 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.263 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -2.009 -0.607 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 7 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0007.pt
historical: 1577.0/6678
[ImagGauss] step 0007 — 6678 pts | opc_moy=0.608 | unseen=5101/6678 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0007.ply
Beam search remain: 493 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 83 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 83 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 83 candidates
move one step: pose_idx = tensor([15,  0, 18,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([15,  0, 18,  2,  0], device='cuda:0')
  MAGICIAN : ['-7.698', '13.423', '-20.779', '0.000', '0.000']
  ROS      : x=-2.26 m  y=-0.87 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.263 m, y=-0.871 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-2.263 m  y=-0.871 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.263 m, y=-0.871 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -2.033 -0.704 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 8 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0008.pt
historical: 1394.0/5111
[ImagGauss] step 0008 — 5111 pts | opc_moy=0.596 | unseen=3717/5111 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0008.ply
Beam search remain: 492 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 89 candidates
Beam search step 4/10
Top 10 beams from 85 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
Beam search step 6/10
Top 10 beams from 83 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 82 candidates
Beam search step 9/10
Top 10 beams from 88 candidates
Beam search step 10/10
Top 10 beams from 83 candidates
move one step: pose_idx = tensor([15,  1, 18,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([15,  1, 18,  2,  0], device='cuda:0')
  MAGICIAN : ['-7.698', '14.423', '-20.779', '0.000', '0.000']
  ROS      : x=-2.26 m  y=-0.87 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.263 m, y=-0.871 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-2.263 m  y=-0.871 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'



============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 21,  1,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '-11.614', '-30.000', '0.000']
  ROS      : x=-1.35 m  y=-0.58 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.347 m, y=-0.579 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-1.347 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.347 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -1.156 -0.588 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 26 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0026.pt
historical: 256.0/567
[ImagGauss] step 0026 — 567 pts | opc_moy=0.645 | unseen=311/567 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0026.ply
Beam search remain: 476 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 38 candidates
Beam search step 3/10
Top 10 beams from 78 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 75 candidates
Beam search step 6/10
Top 10 beams from 67 candidates
Beam search step 7/10
Top 10 beams from 71 candidates
Beam search step 8/10
Top 10 beams from 68 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([16,  1, 22,  1,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 22,  1,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '-8.559', '-30.000', '0.000']
  ROS      : x=-1.04 m  y=-0.58 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.041 m, y=-0.579 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-1.041 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.041 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.931 -0.573 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 27 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0027.pt
[TSDF snap] 19059 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/tsdf_snapshots/tsdf_step_0027.ply
historical: 233.0/505
[ImagGauss] step 0027 — 505 pts | opc_moy=0.650 | unseen=272/505 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0027.ply
Beam search remain: 475 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 40 candidates
Beam search step 3/10
Top 10 beams from 84 candidates
Beam search step 4/10
Top 10 beams from 71 candidates
Beam search step 5/10
Top 10 beams from 70 candidates
Beam search step 6/10
Top 10 beams from 69 candidates
Beam search step 7/10
Top 10 beams from 68 candidates
Beam search step 8/10
Top 10 beams from 70 candidates
Beam search step 9/10
Top 10 beams from 76 candidates
Beam search step 10/10
Top 10 beams from 76 candidates
move one step: pose_idx = tensor([16,  1, 23,  1,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 23,  1,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '-5.503', '-30.000', '0.000']
  ROS      : x=-0.74 m  y=-0.58 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.736 m, y=-0.579 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-0.736 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.736 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.628 -0.538 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 28 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0028.pt
historical: 228.0/487
[ImagGauss] step 0028 — 487 pts | opc_moy=0.653 | unseen=259/487 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0028.ply
Beam search remain: 474 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 41 candidates
Beam search step 3/10
Top 10 beams from 82 candidates
Beam search step 4/10
Top 10 beams from 69 candidates
Beam search step 5/10
Top 10 beams from 69 candidates
Beam search step 6/10
Top 10 beams from 66 candidates
Beam search step 7/10
Top 10 beams from 71 candidates
Beam search step 8/10
Top 10 beams from 77 candidates
Beam search step 9/10
Top 10 beams from 77 candidates
Beam search step 10/10
Top 10 beams from 79 candidates
move one step: pose_idx = tensor([16,  1, 24,  1,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 24,  1,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '-2.448', '-30.000', '0.000']
  ROS      : x=-0.43 m  y=-0.58 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.430 m, y=-0.579 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-0.430 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.430 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.326 -0.504 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 29 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0029.pt
historical: 232.0/490
[ImagGauss] step 0029 — 490 pts | opc_moy=0.651 | unseen=258/490 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0029.ply
Beam search remain: 473 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 41 candidates
Beam search step 3/10
Top 10 beams from 80 candidates
Beam search step 4/10
Top 10 beams from 67 candidates
Beam search step 5/10
Top 10 beams from 66 candidates
Beam search step 6/10
Top 10 beams from 63 candidates
Beam search step 7/10
Top 10 beams from 68 candidates
Beam search step 8/10
Top 10 beams from 66 candidates
Beam search step 9/10
Top 10 beams from 68 candidates
Beam search step 10/10
Top 10 beams from 64 candidates
move one step: pose_idx = tensor([16,  1, 25,  1,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 25,  1,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '0.607', '-30.000', '0.000']
  ROS      : x=-0.12 m  y=-0.58 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.125 m, y=-0.579 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-0.125 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.125 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.020 -0.502 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 30 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0030.pt
[TSDF snap] 19121 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/tsdf_snapshots/tsdf_step_0030.ply
Processing pose 30...
==========current coverage: 0.022727272727272728
historical: 214.0/435
[ImagGauss] step 0030 — 435 pts | opc_moy=0.723 | unseen=221/435 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0030.ply
Beam search remain: 472 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 41 candidates
Beam search step 3/10
Top 10 beams from 74 candidates
Beam search step 4/10
Top 10 beams from 65 candidates
Beam search step 5/10
Top 10 beams from 67 candidates
Beam search step 6/10
Top 10 beams from 58 candidates
Beam search step 7/10
Top 10 beams from 65 candidates
Beam search step 8/10
Top 10 beams from 60 candidates
Beam search step 9/10
Top 10 beams from 63 candidates
Beam search step 10/10
Top 10 beams from 60 candidates
move one step: pose_idx = tensor([16,  1, 25,  0,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 25,  0,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '0.607', '-60.000', '0.000']
  ROS      : x=-0.12 m  y=-0.58 m  θ=0°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.125 m, y=-0.579 m, θ=0.0°, head_tilt=45.3°)
[navigate_to] → x=-0.125 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.125 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: -0.042 -0.503 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 31 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0031.pt
historical: 108.0/261
[ImagGauss] step 0031 — 261 pts | opc_moy=0.746 | unseen=153/261 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0031.ply
Beam search remain: 471 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 30 candidates
Beam search step 3/10
Top 10 beams from 75 candidates
Beam search step 4/10
Top 10 beams from 76 candidates
Beam search step 5/10
Top 10 beams from 74 candidates
Beam search step 6/10
Top 10 beams from 67 candidates
Beam search step 7/10
Top 10 beams from 73 candidates
Beam search step 8/10
Top 10 beams from 75 candidates
Beam search step 9/10
Top 10 beams from 74 candidates
Beam search step 10/10
Top 10 beams from 71 candidates
move one step: pose_idx = tensor([16,  1, 26,  0,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 26,  0,  0], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '3.662', '-60.000', '0.000']
  ROS      : x=0.18 m  y=-0.58 m  θ=0°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.181 m, y=-0.579 m, θ=0.0°, head_tilt=45.3°)
[navigate_to] → x=0.181 m  y=-0.579 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.181 m, y=-0.579 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: 0.263 -0.521 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 32 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0032.pt
historical: 120.0/235
[ImagGauss] step 0032 — 235 pts | opc_moy=0.727 | unseen=115/235 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0032.ply
Beam search remain: 470 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 31 candidates
Beam search step 3/10
Top 10 beams from 75 candidates
Beam search step 4/10
Top 10 beams from 75 candidates
Beam search step 5/10
Top 10 beams from 74 candidates
Beam search step 6/10
Top 10 beams from 78 candidates
Beam search step 7/10
Top 10 beams from 74 candidates
Beam search step 8/10
Top 10 beams from 76 candidates
Beam search step 9/10
Top 10 beams from 71 candidates
Beam search step 10/10
Top 10 beams from 75 candidates
move one step: pose_idx = tensor([16,  1, 26,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([16,  1, 26,  0,  1], device='cuda:0')
  MAGICIAN : ['-4.775', '14.423', '3.662', '-60.000', '45.000']
  ROS      : x=0.31 m  y=-0.68 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.307 m, y=-0.680 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.307 m  y=-0.680 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.307 m, y=-0.680 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: 0.266 -0.481 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 33 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0033.pt
[TSDF snap] 20024 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/tsdf_snapshots/tsdf_step_0033.ply
historical: 235.0/587
[ImagGauss] step 0033 — 587 pts | opc_moy=0.847 | unseen=352/587 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0033.ply
Beam search remain: 469 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 47 candidates
Beam search step 3/10
Top 10 beams from 74 candidates
Beam search step 4/10
Top 10 beams from 77 candidates
Beam search step 5/10
Top 10 beams from 76 candidates
Beam search step 6/10
Top 10 beams from 72 candidates
Beam search step 7/10
Top 10 beams from 71 candidates
Beam search step 8/10
Top 10 beams from 72 candidates
Beam search step 9/10
Top 10 beams from 70 candidates
Beam search step 10/10
Top 10 beams from 71 candidates
move one step: pose_idx = tensor([15,  1, 26,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([15,  1, 26,  0,  1], device='cuda:0')
  MAGICIAN : ['-7.698', '14.423', '3.662', '-60.000', '45.000']
  ROS      : x=0.31 m  y=-0.97 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.307 m, y=-0.972 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.307 m  y=-0.972 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.307 m, y=-0.972 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: 0.331 -0.760 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 34 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0034.pt
historical: 184.0/471
[ImagGauss] step 0034 — 471 pts | opc_moy=0.830 | unseen=287/471 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0034.ply
Beam search remain: 468 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 49 candidates
Beam search step 3/10
Top 10 beams from 80 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 80 candidates
Beam search step 6/10
Top 10 beams from 86 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([14,  1, 26,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([14,  1, 26,  0,  1], device='cuda:0')
  MAGICIAN : ['-10.620', '14.423', '3.662', '-60.000', '45.000']
  ROS      : x=0.31 m  y=-1.26 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.307 m, y=-1.265 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.307 m  y=-1.265 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.307 m, y=-1.265 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([14,  1, 26,  0,  1], device='cuda:0') — blacklistée (idx + base (-10.62, 14.42, 45.0)).
historical: 166.0/450
[ImagGauss] step 0034 — 450 pts | opc_moy=0.828 | unseen=284/450 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0034.ply
Beam search remain: 468 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 39 candidates
Beam search step 3/10
Top 10 beams from 73 candidates
Beam search step 4/10
Top 10 beams from 61 candidates
Beam search step 5/10
Top 10 beams from 77 candidates
Beam search step 6/10
Top 10 beams from 69 candidates
Beam search step 7/10
Top 10 beams from 64 candidates
Beam search step 8/10
Top 10 beams from 70 candidates
Beam search step 9/10
Top 10 beams from 60 candidates
Beam search step 10/10
Top 10 beams from 70 candidates
move one step: pose_idx = tensor([15,  1, 27,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([15,  1, 27,  0,  1], device='cuda:0')
  MAGICIAN : ['-7.698', '14.423', '6.717', '-60.000', '45.000']
  ROS      : x=0.61 m  y=-0.97 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.612 m, y=-0.972 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.612 m  y=-0.972 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.612 m, y=-0.972 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: 0.579 -0.783 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 35 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0035.pt
==========current coverage: 0.02664576802507837
historical: 186.0/379
[ImagGauss] step 0035 — 379 pts | opc_moy=0.823 | unseen=193/379 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0035.ply
Beam search remain: 467 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 39 candidates
Beam search step 3/10
Top 10 beams from 65 candidates
Beam search step 4/10
Top 10 beams from 69 candidates
Beam search step 5/10
Top 10 beams from 70 candidates
Beam search step 6/10
Top 10 beams from 72 candidates
Beam search step 7/10
Top 10 beams from 84 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 89 candidates
move one step: pose_idx = tensor([15,  0, 27,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([15,  0, 27,  0,  1], device='cuda:0')
  MAGICIAN : ['-7.698', '13.423', '6.717', '-60.000', '45.000']
  ROS      : x=0.61 m  y=-0.97 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.612 m, y=-0.972 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.612 m  y=-0.972 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.612 m, y=-0.972 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: 0.579 -0.784 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 36 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0036.pt
[TSDF snap] 20593 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/tsdf_snapshots/tsdf_step_0036.ply
historical: 188.0/359
[ImagGauss] step 0036 — 359 pts | opc_moy=0.824 | unseen=171/359 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0036.ply
Beam search remain: 466 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 45 candidates
Beam search step 3/10
Top 10 beams from 69 candidates
Beam search step 4/10
Top 10 beams from 68 candidates
Beam search step 5/10
Top 10 beams from 71 candidates
Beam search step 6/10
Top 10 beams from 78 candidates
Beam search step 7/10
Top 10 beams from 89 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 89 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([14,  0, 27,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([14,  0, 27,  0,  1], device='cuda:0')
  MAGICIAN : ['-10.620', '13.423', '6.717', '-60.000', '45.000']
  ROS      : x=0.61 m  y=-1.26 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.612 m, y=-1.265 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.612 m  y=-1.265 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.612 m, y=-1.265 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: 0.656 -1.038 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 37 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0037.pt
historical: 158.0/342
[ImagGauss] step 0037 — 342 pts | opc_moy=0.816 | unseen=184/342 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0037.ply
Beam search remain: 465 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 39 candidates
Beam search step 3/10
Top 10 beams from 72 candidates
Beam search step 4/10
Top 10 beams from 62 candidates
Beam search step 5/10
Top 10 beams from 74 candidates
Beam search step 6/10
Top 10 beams from 83 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 89 candidates
Beam search step 9/10
Top 10 beams from 89 candidates
Beam search step 10/10
Top 10 beams from 89 candidates
move one step: pose_idx = tensor([13,  0, 27,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([13,  0, 27,  0,  1], device='cuda:0')
  MAGICIAN : ['-13.543', '13.423', '6.717', '-60.000', '45.000']
  ROS      : x=0.61 m  y=-1.56 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.612 m, y=-1.557 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.612 m  y=-1.557 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.612 m, y=-1.557 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([13,  0, 27,  0,  1], device='cuda:0') — blacklistée (idx + base (-13.54, 13.42, 45.0)).
historical: 195.0/389
[ImagGauss] step 0037 — 389 pts | opc_moy=0.782 | unseen=194/389 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0037.ply
Beam search remain: 465 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 29 candidates
Beam search step 3/10
Top 10 beams from 71 candidates
Beam search step 4/10
Top 10 beams from 60 candidates
Beam search step 5/10
Top 10 beams from 70 candidates
Beam search step 6/10
Top 10 beams from 63 candidates
Beam search step 7/10
Top 10 beams from 70 candidates
Beam search step 8/10
Top 10 beams from 70 candidates
Beam search step 9/10
Top 10 beams from 70 candidates
Beam search step 10/10
Top 10 beams from 70 candidates
move one step: pose_idx = tensor([14,  0, 28,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([14,  0, 28,  0,  1], device='cuda:0')
  MAGICIAN : ['-10.620', '13.423', '9.772', '-60.000', '45.000']
  ROS      : x=0.92 m  y=-1.26 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.918 m, y=-1.265 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.918 m  y=-1.265 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.918 m, y=-1.265 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: 0.931 -1.187 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 38 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0038.pt
historical: 188.0/427
[ImagGauss] step 0038 — 427 pts | opc_moy=0.784 | unseen=239/427 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0038.ply
Beam search remain: 464 steps
Beam search step 1/10
Top 4 beams from 4 candidates
Beam search step 2/10
Top 10 beams from 22 candidates
Beam search step 3/10
Top 10 beams from 64 candidates
Beam search step 4/10
Top 10 beams from 67 candidates
Beam search step 5/10
Top 10 beams from 65 candidates
Beam search step 6/10
Top 10 beams from 70 candidates
Beam search step 7/10
Top 10 beams from 70 candidates
Beam search step 8/10
Top 10 beams from 70 candidates
Beam search step 9/10
Top 10 beams from 70 candidates
Beam search step 10/10
Top 10 beams from 70 candidates
move one step: pose_idx = tensor([14,  0, 28,  0,  2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([14,  0, 28,  0,  2], device='cuda:0')
  MAGICIAN : ['-10.620', '13.423', '9.772', '-60.000', '90.000']
  ROS      : x=1.08 m  y=-1.25 m  θ=90°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.079 m, y=-1.247 m, θ=90.0°, head_tilt=45.3°)
[navigate_to] → x=1.079 m  y=-1.247 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.079 m, y=-1.247 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([14,  0, 28,  0,  2], device='cuda:0') — blacklistée (idx + base (-10.62, 13.42, 90.0)).
historical: 189.0/423
[ImagGauss] step 0038 — 423 pts | opc_moy=0.788 | unseen=234/423 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0038.ply
Beam search remain: 464 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 15 candidates
Beam search step 3/10
Top 10 beams from 61 candidates
Beam search step 4/10
Top 10 beams from 61 candidates
Beam search step 5/10
Top 10 beams from 55 candidates
Beam search step 6/10
Top 10 beams from 60 candidates
Beam search step 7/10
Top 10 beams from 54 candidates
Beam search step 8/10
Top 10 beams from 68 candidates
Beam search step 9/10
Top 10 beams from 54 candidates
Beam search step 10/10
Top 10 beams from 70 candidates
move one step: pose_idx = tensor([15,  0, 28,  0,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([15,  0, 28,  0,  1], device='cuda:0')
  MAGICIAN : ['-7.698', '13.423', '9.772', '-60.000', '45.000']
  ROS      : x=0.92 m  y=-0.97 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.918 m, y=-0.972 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=0.918 m  y=-0.972 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.918 m, y=-0.972 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([15,  0, 28,  0,  1], device='cuda:0') — blacklistée (idx + base (-7.7, 13.42, 45.0)).
historical: 202.0/433
[ImagGauss] step 0038 — 433 pts | opc_moy=0.792 | unseen=231/433 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0038.ply
Beam search remain: 464 steps
Beam search step 1/10
Top 2 beams from 2 candidates
Beam search step 2/10
Top 9 beams from 9 candidates
Beam search step 3/10
Top 10 beams from 55 candidates
Beam search step 4/10
Top 10 beams from 65 candidates
Beam search step 5/10
Top 10 beams from 54 candidates
Beam search step 6/10
Top 10 beams from 52 candidates
Beam search step 7/10
Top 10 beams from 45 candidates
Beam search step 8/10
Top 10 beams from 43 candidates
Beam search step 9/10
Top 10 beams from 41 candidates
Beam search step 10/10
Top 10 beams from 55 candidates
move one step: pose_idx = tensor([14,  0, 28,  0,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([14,  0, 28,  0,  0], device='cuda:0')
  MAGICIAN : ['-10.620', '13.423', '9.772', '-60.000', '0.000']
  ROS      : x=0.79 m  y=-1.16 m  θ=0°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.792 m, y=-1.163 m, θ=0.0°, head_tilt=45.3°)
[navigate_to] → x=0.792 m  y=-1.163 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.792 m, y=-1.163 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([14,  0, 28,  0,  0], device='cuda:0') — blacklistée (idx + base (-10.62, 13.42, 0.0)).
historical: 203.0/431
[ImagGauss] step 0038 — 431 pts | opc_moy=0.797 | unseen=228/431 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0038.ply
Beam search remain: 464 steps
Beam search step 1/10
Top 1 beams from 1 candidates
Beam search step 2/10
Top 2 beams from 2 candidates
Beam search step 3/10
Top 6 beams from 6 candidates
Beam search step 4/10
Top 10 beams from 19 candidates
Beam search step 5/10
Top 10 beams from 33 candidates
Beam search step 6/10
Top 10 beams from 36 candidates
Beam search step 7/10
Top 10 beams from 31 candidates
Beam search step 8/10
Top 10 beams from 35 candidates
Beam search step 9/10
Top 10 beams from 34 candidates
Beam search step 10/10
Top 10 beams from 39 candidates
move one step: pose_idx = tensor([14,  0, 28,  1,  1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([14,  0, 28,  1,  1], device='cuda:0')
  MAGICIAN : ['-10.620', '13.423', '9.772', '-30.000', '45.000']
  ROS      : x=0.92 m  y=-1.26 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.918 m, y=-1.265 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=0.918 m  y=-1.265 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.918 m, y=-1.265 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([14,  0, 28,  1,  1], device='cuda:0') — blacklistée (idx + base (-10.62, 13.42, 45.0)).
historical: 203.0/430
[ImagGauss] step 0038 — 430 pts | opc_moy=0.790 | unseen=227/430 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/imagined_gaussians/step_0038.ply
Beam search remain: 464 steps
Beam search step 1/10
No valid candidates found!
No valid trajectory found — toutes les poses accessibles sont épuisées.

============================================================
MAGICIAN n'a plus de poses accessibles depuis la position courante.
Vous pouvez naviguer manuellement vers une nouvelle zone.
============================================================
  [g X Y θ] goto manuel  [q] quitter : g 0 0 0 

[MANUAL] Navigation → x=0.00 m  y=0.00 m  θ=0.0°
[navigate_to] → x=0.000 m  y=0.000 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.000 m, y=0.000 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MANUAL] Navigation échouée. Essayer une autre position.
  [g X Y θ] goto manuel  [q] quitter : g -2 -3 0

[MANUAL] Navigation → x=-2.00 m  y=-3.00 m  θ=0.0°
[navigate_to] → x=-2.000 m  y=-3.000 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.000 m, y=-3.000 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=0.0000)
[capture_fk] FK_OK: -1.730 -2.846 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[MANUAL] Frame sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_17h38/frame_0039.pt
[MANUAL] Pose MAGICIAN la plus proche : idx=0  (dist inf u.)

Fermeture connexion SSH…
Disconnected.
Traceback (most recent call last):
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 634, in <module>
    main()
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 491, in main
    results = compute_magician_trajectory_tiago(
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/__init__.py", line 48, in compute_magician_trajectory_tiago
    return _impl(*args, **kwargs)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/magician_planning_tiago.py", line 955, in compute_magician_trajectory_tiago
    camera.update_camera(_manual_idx_ex)
  File "/home/tiago/Bureau/Magician_for_tiago/macarons/utility/macarons_utils.py", line 4026, in update_camera
    self.cam_idx_history = torch.vstack((self.cam_idx_history, new_cam_index))
TypeError: expected Tensor as element 1 in argument 0, but got int
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ 