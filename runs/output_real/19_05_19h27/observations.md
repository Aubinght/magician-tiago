TEST V002 Mardi soir
ne pas compter les echecs comme une pose realisé : sinon sur 20 poses il ne sest deplacé que 4 fois et l'algorithme arrete 

a la fin, tiago s'est bloqué dans un couloir, analyser la sortie finale.

a cause de lerreur le mesh poisson n'a pas ete fais

v ne marche pas
---

Analyse du crash (2026-05-19) :
- Cause : robot coincé dans un couloir → beam search step 1 = 0 candidats valides → `break` sort de la boucle interne mais `beams` contient encore l'initial_beam (non vide) → `beams[0]['trajectory']` est vide → `IndexError: list index out of range` ligne 641
- Fix appliqué : `if not best_trajectory: break` après `best_trajectory = beams[0]['trajectory']` dans magician_planning_tiago.py, permet au code de sarreter proprement.
- Conséquence : _auto_generate_3d() n'a pas tourné (crash avant). Mesh généré manuellement après coup.

Résultat du run :
- 9 frames capturées (frames 0000, 0004, 0006, 0010, 0011, 0013, 0014, 0018, 0019)
- Coverage finale : 9.4% (proxy poses visitées / total grille)
- Boucle complète navigate → capture → TSDF → beam search : validée pour la première fois
- Mesh : scan_final_hires_v02cm_mesh.ply (depth=7, quantile=0.15)


============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 1, 2, 0], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '8.413', '0.000', '0.000']
  ROS      : x=0.66 m  y=0.63 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.656 m, y=0.630 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.656 m  y=0.630 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.656 m, y=0.630 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 1, 2, 0], device='cuda:0') — blacklistée (idx + base (7.31, 11.97, 0.0)).
historical: 2.0/7
Beam search remain: 50 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 67 candidates
Beam search step 3/10
Top 10 beams from 89 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 89 candidates
Beam search step 7/10
Top 10 beams from 92 candidates
Beam search step 8/10
Top 10 beams from 95 candidates
Beam search step 9/10
Top 10 beams from 92 candidates
Beam search step 10/10
Top 10 beams from 91 candidates
move one step: pose_idx = tensor([2, 0, 1, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 2, 1], device='cuda:0')
  MAGICIAN : ['-1.608', '11.970', '8.413', '0.000', '45.000']
  ROS      : x=0.78 m  y=-0.36 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=-0.363 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=0.782 m  y=-0.363 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=-0.363 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 0, 1, 2, 1], device='cuda:0') — blacklistée (idx + base (-1.61, 11.97, 45.0)).
historical: 2.0/7
Beam search remain: 50 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 54 candidates
Beam search step 3/10
Top 10 beams from 85 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 84 candidates
Beam search step 6/10
Top 10 beams from 86 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 95 candidates
Beam search step 9/10
Top 10 beams from 93 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([2, 0, 0, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 0, 2, 0], device='cuda:0')
  MAGICIAN : ['-1.608', '11.970', '-1.462', '0.000', '0.000']
  ROS      : x=-0.33 m  y=-0.26 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
[View] Erreur Open3D : draw_geometries(): incompatible function arguments. The following argument types are supported:
    1. (geometry_list: list[open3d.cuda.pybind.geometry.Geometry], window_name: str = 'Open3D', width: int = 1920, height: int = 1080, left: int = 50, top: int = 50, point_show_normal: bool = False, mesh_show_wireframe: bool = False, mesh_show_back_face: bool = False, lookat: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, up: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, front: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, zoom: Optional[float] = None) -> None

Invoked with: [tensor([[ 1.1793, -0.4250,  0.8250],
        [ 1.2223, -0.3750,  0.8250],
        [ 3.2613,  1.6250,  0.6250],
        ...,
        [ 4.1750, -0.8355,  0.6250],
        [ 4.1845, -0.8250,  0.6250],
        [ 4.1750, -0.8250,  0.6362]])]; kwargs: window_name='TSDF — pose 2', mesh_show_back_face=True
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
[View] Erreur Open3D : draw_geometries(): incompatible function arguments. The following argument types are supported:
    1. (geometry_list: list[open3d.cuda.pybind.geometry.Geometry], window_name: str = 'Open3D', width: int = 1920, height: int = 1080, left: int = 50, top: int = 50, point_show_normal: bool = False, mesh_show_wireframe: bool = False, mesh_show_back_face: bool = False, lookat: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, up: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, front: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, zoom: Optional[float] = None) -> None

Invoked with: [tensor([[ 1.1793, -0.4250,  0.8250],
        [ 1.2223, -0.3750,  0.8250],
        [ 3.2613,  1.6250,  0.6250],
        ...,
        [ 4.1750, -0.8355,  0.6250],
        [ 4.1845, -0.8250,  0.6250],
        [ 4.1750, -0.8250,  0.6362]])]; kwargs: window_name='TSDF — pose 2', mesh_show_back_face=True
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.331 m, y=-0.262 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.331 m  y=-0.262 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.331 m, y=-0.262 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 0, 0, 2, 0], device='cuda:0') — blacklistée (idx + base (-1.61, 11.97, 0.0)).
historical: 2.0/7
Beam search remain: 50 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 27 candidates
Beam search step 3/10
Top 10 beams from 89 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 92 candidates
Beam search step 6/10
Top 10 beams from 96 candidates
Beam search step 7/10
Top 10 beams from 95 candidates
Beam search step 8/10
Top 10 beams from 92 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([2, 0, 1, 2, 7], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 2, 7], device='cuda:0')
  MAGICIAN : ['-1.608', '11.970', '8.413', '0.000', '315.000']
  ROS      : x=0.64 m  y=-0.10 m  θ=315°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.639 m, y=-0.102 m, θ=315.0°, head_tilt=-0.0°)
[navigate_to] → x=0.639 m  y=-0.102 m  θ=315.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.639 m, y=-0.102 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.749 -0.233 1.247
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 4 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0004.pt
historical: 2.0/5
Beam search remain: 49 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 66 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 94 candidates
Beam search step 5/10
Top 10 beams from 97 candidates
Beam search step 6/10
Top 10 beams from 99 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([3, 0, 1, 2, 7], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 1, 2, 7], device='cuda:0')
  MAGICIAN : ['7.308', '11.970', '8.413', '0.000', '315.000']
  ROS      : x=0.64 m  y=0.79 m  θ=315°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.639 m, y=0.790 m, θ=315.0°, head_tilt=-0.0°)
[navigate_to] → x=0.639 m  y=0.790 m  θ=315.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.639 m, y=0.790 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/rtt_deployer] In file: /tmp/dsc/extract_dir/pal_elmo_driver/src/CanOpenElmo.cpp:1788 Sdo Tx Abort, object '0x2500' with subIndex [1] caused error (0x05040001). Message was: <0x584> [8] 80 00 25 01 01 00 04 05
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 1, 2, 7], device='cuda:0') — blacklistée (idx + base (7.31, 11.97, 315.0)).
==========current coverage: 0.020833333333333332
historical: 2.0/5
Beam search remain: 49 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 54 candidates
Beam search step 3/10
Top 10 beams from 94 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 92 candidates
Beam search step 6/10
Top 10 beams from 98 candidates
Beam search step 7/10
Top 10 beams from 99 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([2, 1, 1, 2, 7], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 1, 2, 7], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '8.413', '0.000', '315.000']
  ROS      : x=0.64 m  y=-0.10 m  θ=315°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.639 m, y=-0.102 m, θ=315.0°, head_tilt=-0.0°)
[navigate_to] → x=0.639 m  y=-0.102 m  θ=315.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.639 m, y=-0.102 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.749 -0.234 1.247
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 6 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0006.pt
historical: 2.0/5
Beam search remain: 48 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 69 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 92 candidates
Beam search step 5/10
Top 10 beams from 98 candidates
Beam search step 6/10
Top 10 beams from 99 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([3, 1, 1, 2, 7], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 1, 2, 7], device='cuda:0')
  MAGICIAN : ['7.308', '12.970', '8.413', '0.000', '315.000']
  ROS      : x=0.64 m  y=0.79 m  θ=315°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
[View] Erreur Open3D : draw_geometries(): incompatible function arguments. The following argument types are supported:
    1. (geometry_list: list[open3d.cuda.pybind.geometry.Geometry], window_name: str = 'Open3D', width: int = 1920, height: int = 1080, left: int = 50, top: int = 50, point_show_normal: bool = False, mesh_show_wireframe: bool = False, mesh_show_back_face: bool = False, lookat: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, up: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, front: Optional[numpy.ndarray[numpy.float64[3, 1]]] = None, zoom: Optional[float] = None) -> None

Invoked with: [tensor([[ 1.6250, -2.7394,  0.6750],
        [ 1.6250, -2.7476,  0.7250],
        [ 1.6250, -2.7417,  0.7750],
        ...,
        [ 1.6250, -1.6250,  0.6904],
        [ 1.6750, -1.6750,  0.6893],
        [ 1.6750, -1.6250,  0.6912]])]; kwargs: window_name='TSDF — pose 6', mesh_show_back_face=True
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.639 m, y=0.790 m, θ=315.0°, head_tilt=-0.0°)
[navigate_to] → x=0.639 m  y=0.790 m  θ=315.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.639 m, y=0.790 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 1, 1, 2, 7], device='cuda:0') — blacklistée (idx + base (7.31, 12.97, 315.0)).
historical: 2.0/5
Beam search remain: 48 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 57 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 82 candidates
Beam search step 5/10
Top 10 beams from 78 candidates
Beam search step 6/10
Top 10 beams from 86 candidates
Beam search step 7/10
Top 10 beams from 85 candidates
Beam search step 8/10
Top 10 beams from 83 candidates
Beam search step 9/10
Top 10 beams from 82 candidates
Beam search step 10/10
Top 10 beams from 82 candidates
move one step: pose_idx = tensor([2, 1, 1, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 1, 2, 0], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '8.413', '0.000', '0.000']
  ROS      : x=0.66 m  y=-0.26 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.656 m, y=-0.262 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.656 m  y=-0.262 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.656 m, y=-0.262 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 1, 1, 2, 0], device='cuda:0') — blacklistée (idx + base (-1.61, 12.97, 0.0)).
historical: 2.0/5
Beam search remain: 48 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 45 candidates
Beam search step 3/10
Top 10 beams from 94 candidates
Beam search step 4/10
Top 10 beams from 87 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
Beam search step 6/10
Top 10 beams from 92 candidates
Beam search step 7/10
Top 10 beams from 95 candidates
Beam search step 8/10
Top 10 beams from 98 candidates
Beam search step 9/10
Top 10 beams from 98 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([1, 1, 1, 2, 7], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 1, 1, 2, 7], device='cuda:0')
  MAGICIAN : ['-10.525', '12.970', '8.413', '0.000', '315.000']
  ROS      : x=0.64 m  y=-0.99 m  θ=315°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.639 m, y=-0.993 m, θ=315.0°, head_tilt=-0.0°)
[navigate_to] → x=0.639 m  y=-0.993 m  θ=315.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.639 m, y=-0.993 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([1, 1, 1, 2, 7], device='cuda:0') — blacklistée (idx + base (-10.53, 12.97, 315.0)).
historical: 2.0/5
Beam search remain: 48 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 32 candidates
Beam search step 3/10
Top 10 beams from 67 candidates
Beam search step 4/10
Top 10 beams from 72 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 95 candidates
Beam search step 7/10
Top 10 beams from 99 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([2, 1, 1, 1, 7], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 1, 1, 7], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '8.413', '-30.000', '315.000']
  ROS      : x=0.64 m  y=-0.10 m  θ=315°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.639 m, y=-0.102 m, θ=315.0°, head_tilt=30.0°)
[navigate_to] → x=0.639 m  y=-0.102 m  θ=315.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.639 m, y=-0.102 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: 0.713 -0.194 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 10 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0010.pt
Processing pose 10...
==========current coverage: 0.041666666666666664
historical: 4.0/6
Beam search remain: 47 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 31 candidates
Beam search step 3/10
Top 10 beams from 67 candidates
Beam search step 4/10
Top 10 beams from 65 candidates
Beam search step 5/10
Top 10 beams from 96 candidates
Beam search step 6/10
Top 10 beams from 95 candidates
Beam search step 7/10
Top 10 beams from 93 candidates
Beam search step 8/10
Top 10 beams from 89 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([2, 1, 1, 1, 6], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 1, 1, 6], device='cuda:0')
  MAGICIAN : ['-1.608', '12.970', '8.413', '-30.000', '270.000']
  ROS      : x=0.74 m  y=0.02 m  θ=270°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.740 m, y=0.024 m, θ=270.0°, head_tilt=30.0°)
[navigate_to] → x=0.740 m  y=0.024 m  θ=270.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.740 m, y=0.024 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: 0.716 -0.196 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 11 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0011.pt
historical: 1.0/1
Beam search remain: 46 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 67 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 94 candidates
Beam search step 5/10
Top 10 beams from 98 candidates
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
move one step: pose_idx = tensor([3, 1, 1, 1, 6], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 1, 1, 6], device='cuda:0')
  MAGICIAN : ['7.308', '12.970', '8.413', '-30.000', '270.000']
  ROS      : x=0.74 m  y=0.92 m  θ=270°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.740 m, y=0.916 m, θ=270.0°, head_tilt=30.0°)
[navigate_to] → x=0.740 m  y=0.916 m  θ=270.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.740 m, y=0.916 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 1, 1, 1, 6], device='cuda:0') — blacklistée (idx + base (7.31, 12.97, 270.0)).
historical: 1.0/1
Beam search remain: 46 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 55 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 75 candidates
Beam search step 8/10
Top 10 beams from 73 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([1, 1, 1, 1, 6], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 1, 1, 1, 6], device='cuda:0')
  MAGICIAN : ['-10.525', '12.970', '8.413', '-30.000', '270.000']
  ROS      : x=0.74 m  y=-0.87 m  θ=270°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.740 m, y=-0.867 m, θ=270.0°, head_tilt=30.0°)
[navigate_to] → x=0.740 m  y=-0.867 m  θ=270.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.740 m, y=-0.867 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 0.850 -0.969 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 13 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0013.pt
historical: 1.0/1
Beam search remain: 45 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 56 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 80 candidates
Beam search step 6/10
Top 10 beams from 75 candidates
Beam search step 7/10
Top 10 beams from 73 candidates
Beam search step 8/10
Top 10 beams from 73 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 74 candidates
move one step: pose_idx = tensor([0, 1, 1, 1, 6], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 1, 1, 1, 6], device='cuda:0')
  MAGICIAN : ['-19.442', '12.970', '8.413', '-30.000', '270.000']
  ROS      : x=0.74 m  y=-1.76 m  θ=270°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.740 m, y=-1.759 m, θ=270.0°, head_tilt=30.0°)
[navigate_to] → x=0.740 m  y=-1.759 m  θ=270.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.740 m, y=-1.759 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 0.721 -1.944 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 14 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0014.pt
historical: 1.0/1
Beam search remain: 44 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 53 candidates
Beam search step 3/10
Top 10 beams from 84 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 75 candidates
Beam search step 6/10
Top 10 beams from 73 candidates
Beam search step 7/10
Top 10 beams from 73 candidates
Beam search step 8/10
Top 10 beams from 73 candidates
Beam search step 9/10
Top 10 beams from 74 candidates
Beam search step 10/10
Top 10 beams from 82 candidates
move one step: pose_idx = tensor([0, 0, 1, 1, 6], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 1, 1, 6], device='cuda:0')
  MAGICIAN : ['-19.442', '11.970', '8.413', '-30.000', '270.000']
  ROS      : x=0.74 m  y=-1.76 m  θ=270°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.740 m, y=-1.759 m, θ=270.0°, head_tilt=30.0°)
[navigate_to] → x=0.740 m  y=-1.759 m  θ=270.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.740 m, y=-1.759 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([0, 0, 1, 1, 6], device='cuda:0') — blacklistée (idx + base (-19.44, 11.97, 270.0)).
==========current coverage: 0.07291666666666667
historical: 1.0/1
Beam search remain: 44 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 41 candidates
Beam search step 3/10
Top 10 beams from 68 candidates
Beam search step 4/10
Top 10 beams from 68 candidates
Beam search step 5/10
Top 10 beams from 69 candidates
Beam search step 6/10
Top 10 beams from 70 candidates
Beam search step 7/10
Top 10 beams from 71 candidates
Beam search step 8/10
Top 10 beams from 72 candidates
Beam search step 9/10
Top 10 beams from 74 candidates
Beam search step 10/10
Top 10 beams from 82 candidates
move one step: pose_idx = tensor([0, 1, 0, 1, 6], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 1, 0, 1, 6], device='cuda:0')
  MAGICIAN : ['-19.442', '12.970', '-1.462', '-30.000', '270.000']
  ROS      : x=-0.25 m  y=-1.76 m  θ=270°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.248 m, y=-1.759 m, θ=270.0°, head_tilt=30.0°)
[navigate_to] → x=-0.248 m  y=-1.759 m  θ=270.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.248 m, y=-1.759 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/rtt_deployer] In file: /tmp/dsc/extract_dir/pal_csp_ctrl/src/PalAdinMotorChannel.cpp:758 Error in actuator controller 'torso_lift_motor', error updating motor state
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([0, 1, 0, 1, 6], device='cuda:0') — blacklistée (idx + base (-19.44, 12.97, 270.0)).
historical: 1.0/1
Beam search remain: 44 steps
Beam search step 1/10
Top 2 beams from 2 candidates
Beam search step 2/10
Top 10 beams from 15 candidates
Beam search step 3/10
Top 10 beams from 78 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 73 candidates
Beam search step 6/10
Top 10 beams from 71 candidates
Beam search step 7/10
Top 10 beams from 72 candidates
Beam search step 8/10
Top 10 beams from 79 candidates
Beam search step 9/10
Top 10 beams from 81 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([0, 1, 1, 1, 5], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 1, 1, 1, 5], device='cuda:0')
  MAGICIAN : ['-19.442', '12.970', '8.413', '-30.000', '225.000']
  ROS      : x=0.90 m  y=-1.74 m  θ=225°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.901 m, y=-1.742 m, θ=225.0°, head_tilt=30.0°)
[navigate_to] → x=0.901 m  y=-1.742 m  θ=225.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.901 m, y=-1.742 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/rtt_deployer] In file: /tmp/dsc/extract_dir/pal_elmo_driver/src/CanOpenElmo.cpp:1788 Sdo Tx Abort, object '0x2500' with subIndex [1] caused error (0x05040001). Message was: <0x582> [8] 80 00 25 01 01 00 04 05
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([0, 1, 1, 1, 5], device='cuda:0') — blacklistée (idx + base (-19.44, 12.97, 225.0)).
historical: 1.0/1
Beam search remain: 44 steps
Beam search step 1/10
Top 1 beams from 1 candidates
Beam search step 2/10
Top 7 beams from 7 candidates
Beam search step 3/10
Top 10 beams from 50 candidates
Beam search step 4/10
Top 10 beams from 79 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 87 candidates
Beam search step 7/10
Top 10 beams from 82 candidates
Beam search step 8/10
Top 10 beams from 80 candidates
Beam search step 9/10
Top 10 beams from 80 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([0, 1, 1, 1, 7], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 1, 1, 1, 7], device='cuda:0')
  MAGICIAN : ['-19.442', '12.970', '8.413', '-30.000', '315.000']
  ROS      : x=0.64 m  y=-1.88 m  θ=315°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.639 m, y=-1.885 m, θ=315.0°, head_tilt=30.0°)
[navigate_to] → x=0.639 m  y=-1.885 m  θ=315.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.639 m, y=-1.885 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 0.823 -1.876 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 18 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0018.pt
historical: 3.0/5
Beam search remain: 43 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 37 candidates
Beam search step 3/10
Top 10 beams from 79 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 91 candidates
Beam search step 7/10
Top 10 beams from 91 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([0, 1, 1, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 1, 1, 1, 0], device='cuda:0')
  MAGICIAN : ['-19.442', '12.970', '8.413', '-30.000', '0.000']
  ROS      : x=0.66 m  y=-2.05 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter :  
[MagicianBridge] Goal converti : TiagoGoal(x=0.656 m, y=-2.045 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=0.656 m  y=-2.045 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.656 m, y=-2.045 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 0.826 -2.014 1.284
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 19 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/19_05_19h27/frame_0019.pt
historical: 134.0/2092
Beam search remain: 42 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 53 candidates
Beam search step 3/10
Top 10 beams from 85 candidates
Beam search step 4/10
Top 10 beams from 90 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
Beam search step 6/10
Top 10 beams from 94 candidates
Beam search step 7/10
Top 10 beams from 98 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([0, 1, 1, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 1, 1, 1, 1], device='cuda:0')
  MAGICIAN : ['-19.442', '12.970', '8.413', '-30.000', '45.000']
  ROS      : x=0.78 m  y=-2.15 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.782 m, y=-2.147 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=0.782 m  y=-2.147 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.782 m, y=-2.147 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/rtt_deployer] In file: /tmp/dsc/extract_dir/pal_elmo_driver/src/CanOpenElmo.cpp:1788 Sdo Tx Abort, object '0x2500' with subIndex [1] caused error (0x05040001). Message was: <0x581> [8] 80 00 25 01 01 00 04 05
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([0, 1, 1, 1, 1], device='cuda:0') — blacklistée (idx + base (-19.44, 12.97, 45.0)).
Processing pose 20...
Recomputing surface from TSDF…
==========current coverage: 0.09375
historical: 142.0/3275
Beam search remain: 42 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 41 candidates
Beam search step 3/10
Top 10 beams from 77 candidates
Beam search step 4/10
Top 10 beams from 83 candidates
Beam search step 5/10
Top 10 beams from 85 candidates
Beam search step 6/10
Top 10 beams from 92 candidates
Beam search step 7/10
Top 10 beams from 95 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([1, 1, 1, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 1, 1, 1, 0], device='cuda:0')
  MAGICIAN : ['-10.525', '12.970', '8.413', '-30.000', '0.000']
  ROS      : x=0.66 m  y=-1.15 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.656 m, y=-1.154 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=0.656 m  y=-1.154 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.656 m, y=-1.154 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([1, 1, 1, 1, 0], device='cuda:0') — blacklistée (idx + base (-10.53, 12.97, 0.0)).
historical: 138.0/3322
Beam search remain: 42 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 30 candidates
Beam search step 3/10
Top 10 beams from 65 candidates
Beam search step 4/10
Top 10 beams from 70 candidates
Beam search step 5/10
Top 10 beams from 75 candidates
Beam search step 6/10
Top 10 beams from 86 candidates
Beam search step 7/10
Top 10 beams from 88 candidates
Beam search step 8/10
Top 10 beams from 95 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 99 candidates
move one step: pose_idx = tensor([0, 0, 1, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 1, 1, 0], device='cuda:0')
  MAGICIAN : ['-19.442', '11.970', '8.413', '-30.000', '0.000']
  ROS      : x=0.66 m  y=-2.05 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.656 m, y=-2.045 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=0.656 m  y=-2.045 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.656 m, y=-2.045 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([0, 0, 1, 1, 0], device='cuda:0') — blacklistée (idx + base (-19.44, 11.97, 0.0)).
historical: 93.0/3275
Beam search remain: 42 steps
Beam search step 1/10
Top 4 beams from 4 candidates
Beam search step 2/10
Top 10 beams from 18 candidates
Beam search step 3/10
Top 10 beams from 50 candidates
Beam search step 4/10
Top 10 beams from 48 candidates
Beam search step 5/10
Top 10 beams from 48 candidates
Beam search step 6/10
Top 10 beams from 49 candidates
Beam search step 7/10
Top 10 beams from 49 candidates
Beam search step 8/10
Top 10 beams from 49 candidates
Beam search step 9/10
Top 10 beams from 49 candidates
Beam search step 10/10
Top 10 beams from 50 candidates
move one step: pose_idx = tensor([0, 1, 0, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 1, 0, 1, 0], device='cuda:0')
  MAGICIAN : ['-19.442', '12.970', '-1.462', '-30.000', '0.000']
  ROS      : x=-0.33 m  y=-2.05 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.331 m, y=-2.045 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-0.331 m  y=-2.045 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.331 m, y=-2.045 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([0, 1, 0, 1, 0], device='cuda:0') — blacklistée (idx + base (-19.44, 12.97, 0.0)).
historical: 100.0/3221
Beam search remain: 42 steps
Beam search step 1/10
No valid candidates found!

Fermeture connexion SSH…
Disconnected.
Traceback (most recent call last):
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 481, in <module>
    main()
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 428, in main
    results = compute_magician_trajectory_tiago(
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/__init__.py", line 48, in compute_magician_trajectory_tiago
    return _impl(*args, **kwargs)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/magician_planning_tiago.py", line 641, in compute_magician_trajectory_tiago
    next_idx        = best_trajectory[0]
IndexError: list index out of range
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ 
