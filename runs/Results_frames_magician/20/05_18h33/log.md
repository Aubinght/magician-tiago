Observations: 
- mur du fond ondulé a cause de l'ombre, voir en postproduction peut etre refaire un nuage de point limité à3m de la vue -> d à 3m à corrigé en post prod. voir si on corrige dans magician directement.
- parfois le robot ne bouge pas et dis navigation sucess, surement a cause d'un pas de magician qui lui parait plus grand mais pour tiago se deplacr de 10 cm il ne le fait pas, peut etre on peut dire a magician de skipper pour cette fois, mais de pouvoir la reproposer.

- j'ai remarqué quil a propose deux fois deux suite exactement al meme position 2.12 -1.01 90 0, a verifier. -> fix docs/beam_search_duplicate_pose. beam_search peut proposer la meme position, s'il n'y a pas d'autres voisin.

- il sest pris le bureau en position x=-3.5 a la frame 52 peut etre que ca va niquer les calculs.


 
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

  ==========================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-12.950', '0.000', '0.000']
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
[capture_fk] FK_OK: -1.181 -0.886 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 2 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0002.pt
historical: 0.0/0
Beam search remain: 498 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 71 candidates
Beam search step 3/10
Top 10 beams from 97 candidates
Beam search step 4/10
Top 10 beams from 90 candidates
Beam search step 5/10
Top 10 beams from 91 candidates
Beam search step 6/10
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 82 candidates
Beam search step 8/10
Top 10 beams from 81 candidates
Beam search step 9/10
Top 10 beams from 75 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([1, 0, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['-19.150', '13.430', '-12.950', '0.000', '0.000']
  ROS      : x=-1.48 m  y=-2.02 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.480 m, y=-2.016 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.480 m  y=-2.016 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.480 m, y=-2.016 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.273 -1.863 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 3 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0003.pt
historical: 0.0/0
Beam search remain: 497 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 90 candidates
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
move one step: pose_idx = tensor([0, 0, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-12.950', '0.000', '0.000']
  ROS      : x=-1.48 m  y=-3.11 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.480 m, y=-3.106 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.480 m  y=-3.106 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.480 m, y=-3.106 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.312 -2.948 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 4 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0004.pt
historical: 0.0/0
Beam search remain: 496 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 56 candidates
Beam search step 3/10
Top 10 beams from 88 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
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
move one step: pose_idx = tensor([0, 0, 2, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 2, 2, 0], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-22.250', '0.000', '0.000']
  ROS      : x=-2.41 m  y=-3.11 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.410 m, y=-3.106 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-2.410 m  y=-3.106 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.410 m, y=-3.106 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0162 rad (commande=-0.0000)
[capture_fk] FK_OK: -2.167 -2.966 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 5 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0005.pt
==========current coverage: 0.06
historical: 0.0/0
Beam search remain: 495 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 56 candidates
Beam search step 3/10
Top 10 beams from 88 candidates
Beam search step 4/10
Top 10 beams from 81 candidates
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
  MAGICIAN : ['-30.050', '13.430', '-31.550', '0.000', '0.000']
  ROS      : x=-3.34 m  y=-3.11 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-3.340 m, y=-3.106 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-3.340 m  y=-3.106 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-3.340 m, y=-3.106 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0162 rad (commande=-0.0000)
[capture_fk] FK_OK: -3.086 -2.978 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 6 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0006.pt
historical: 0.0/0
Beam search remain: 494 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 56 candidates
Beam search step 3/10
Top 10 beams from 80 candidates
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
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([0, 0, 0, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 0, 2, 0], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-40.850', '0.000', '0.000']
  ROS      : x=-4.27 m  y=-3.11 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-4.270 m, y=-3.106 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-4.270 m  y=-3.106 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-4.270 m, y=-3.106 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -4.017 -3.001 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 7 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0007.pt
historical: 0.0/0
Beam search remain: 493 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 43 candidates
Beam search step 3/10
Top 10 beams from 78 candidates
Beam search step 4/10
Top 10 beams from 73 candidates
Beam search step 5/10
Top 10 beams from 72 candidates
Beam search step 6/10
Top 10 beams from 72 candidates
Beam search step 7/10
Top 10 beams from 72 candidates
Beam search step 8/10
Top 10 beams from 72 candidates
Beam search step 9/10
Top 10 beams from 72 candidates
Beam search step 10/10
Top 10 beams from 72 candidates
move one step: pose_idx = tensor([0, 0, 0, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 0, 1, 0], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-40.850', '-30.000', '0.000']
  ROS      : x=-4.27 m  y=-3.11 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter :  
[MagicianBridge] Goal converti : TiagoGoal(x=-4.270 m, y=-3.106 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-4.270 m  y=-3.106 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-4.270 m, y=-3.106 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: -4.070 -3.001 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 8 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0008.pt
historical: 0.0/0
Beam search remain: 492 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 42 candidates
Beam search step 3/10
Top 10 beams from 72 candidates
Beam search step 4/10
Top 10 beams from 70 candidates
Beam search step 5/10
Top 10 beams from 70 candidates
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
move one step: pose_idx = tensor([0, 0, 0, 0, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 0, 0, 0], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-40.850', '-60.000', '0.000']
  ROS      : x=-4.27 m  y=-3.11 m  θ=0°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-4.270 m, y=-3.106 m, θ=0.0°, head_tilt=45.3°)
[navigate_to] → x=-4.270 m  y=-3.106 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-4.270 m, y=-3.106 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: -4.093 -3.002 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 9 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0009.pt
historical: 1.0/1
Beam search remain: 491 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 32 candidates
Beam search step 3/10
Top 10 beams from 71 candidates
Beam search step 4/10
Top 10 beams from 70 candidates
Beam search step 5/10
Top 10 beams from 75 candidates
Beam search step 6/10
Top 10 beams from 87 candidates
Beam search step 7/10
Top 10 beams from 85 candidates
Beam search step 8/10
Top 10 beams from 84 candidates
Beam search step 9/10
Top 10 beams from 98 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([0, 0, 0, 0, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 0, 0, 1], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-40.850', '-60.000', '45.000']
  ROS      : x=-4.14 m  y=-3.21 m  θ=45°  tilt=45°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-4.144 m, y=-3.208 m, θ=45.0°, head_tilt=45.3°)
[navigate_to] → x=-4.144 m  y=-3.208 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-4.144 m, y=-3.208 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: timeout stabilisation tete
[capture_fk] FK_OK: -4.121 -3.004 1.435
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 10 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0010.pt
Processing pose 10...
==========current coverage: 0.11
historical: 42.0/42
Beam search remain: 490 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 32 candidates
Beam search step 3/10
Top 10 beams from 79 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 94 candidates
Beam search step 6/10
Top 10 beams from 99 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 99 candidates
move one step: pose_idx = tensor([0, 0, 0, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 0, 1, 1], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-40.850', '-30.000', '45.000']
  ROS      : x=-4.14 m  y=-3.21 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-4.144 m, y=-3.208 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=-4.144 m  y=-3.208 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-4.144 m, y=-3.208 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: -4.106 -2.987 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 11 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0011.pt
historical: 1343.0/5568
Beam search remain: 489 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 36 candidates
Beam search step 3/10
Top 10 beams from 89 candidates
Beam search step 4/10
Top 10 beams from 94 candidates
Beam search step 5/10
Top 10 beams from 96 candidates
Beam search step 6/10
Top 10 beams from 100 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 94 candidates
Beam search step 10/10
Top 10 beams from 97 candidates
move one step: pose_idx = tensor([0, 0, 1, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([0, 0, 1, 1, 1], device='cuda:0')
  MAGICIAN : ['-30.050', '13.430', '-31.550', '-30.000', '45.000']
  ROS      : x=-3.21 m  y=-3.21 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-3.214 m, y=-3.208 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=-3.214 m  y=-3.208 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-3.214 m, y=-3.208 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -3.218 -3.063 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 12 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0012.pt
historical: 1676.0/7624
Beam search remain: 488 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 52 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 95 candidates
Beam search step 5/10
Top 10 beams from 100 candidates
Beam search step 6/10
Top 10 beams from 100 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 97 candidates
Beam search step 9/10
Top 10 beams from 97 candidates
Beam search step 10/10
Top 10 beams from 99 candidates
move one step: pose_idx = tensor([1, 0, 1, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 1, 1, 1], device='cuda:0')
  MAGICIAN : ['-19.150', '13.430', '-31.550', '-30.000', '45.000']
  ROS      : x=-3.21 m  y=-2.12 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-3.214 m, y=-2.118 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=-3.214 m  y=-2.118 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-3.214 m, y=-2.118 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -3.192 -2.013 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 13 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0013.pt
historical: 3237.0/16920
Beam search remain: 487 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 69 candidates
Beam search step 3/10
Top 10 beams from 98 candidates
Beam search step 4/10
Top 10 beams from 100 candidates
Beam search step 5/10
Top 10 beams from 100 candidates
Beam search step 6/10
Top 10 beams from 99 candidates
Beam search step 7/10
Top 10 beams from 96 candidates
Beam search step 8/10
Top 10 beams from 95 candidates
Beam search step 9/10
Top 10 beams from 99 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([1, 0, 2, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 2, 1, 1], device='cuda:0')
  MAGICIAN : ['-19.150', '13.430', '-22.250', '-30.000', '45.000']
  ROS      : x=-2.28 m  y=-2.12 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.284 m, y=-2.118 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=-2.284 m  y=-2.118 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.284 m, y=-2.118 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -2.304 -1.972 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 14 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0014.pt
historical: 4706.0/20251
Beam search remain: 486 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 69 candidates
Beam search step 3/10
Top 10 beams from 96 candidates
Beam search step 4/10
Top 10 beams from 97 candidates
Beam search step 5/10
Top 10 beams from 97 candidates
Beam search step 6/10
Top 10 beams from 98 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 98 candidates
move one step: pose_idx = tensor([1, 0, 3, 1, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 3, 1, 1], device='cuda:0')
  MAGICIAN : ['-19.150', '13.430', '-12.950', '-30.000', '45.000']
  ROS      : x=-1.35 m  y=-2.12 m  θ=45°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.354 m, y=-2.118 m, θ=45.0°, head_tilt=30.0°)
[navigate_to] → x=-1.354 m  y=-2.118 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.354 m, y=-2.118 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -1.382 -1.967 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 15 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0015.pt
==========current coverage: 0.16
historical: 4577.0/17798
Beam search remain: 485 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 68 candidates
Beam search step 3/10
Top 10 beams from 94 candidates
Beam search step 4/10
Top 10 beams from 96 candidates
Beam search step 5/10
Top 10 beams from 95 candidates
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
move one step: pose_idx = tensor([1, 0, 3, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 3, 2, 1], device='cuda:0')
  MAGICIAN : ['-19.150', '13.430', '-12.950', '0.000', '45.000']
  ROS      : x=-1.35 m  y=-2.12 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.354 m, y=-2.118 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.354 m  y=-2.118 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.354 m, y=-2.118 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0039 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.346 -1.927 1.394
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 16 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0016.pt
historical: 5365.0/18896
Beam search remain: 484 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 59 candidates
Beam search step 3/10
Top 10 beams from 95 candidates
Beam search step 4/10
Top 10 beams from 93 candidates
Beam search step 5/10
Top 10 beams from 95 candidates
Beam search step 6/10
Top 10 beams from 97 candidates
Beam search step 7/10
Top 10 beams from 98 candidates
Beam search step 8/10
Top 10 beams from 97 candidates
Beam search step 9/10
Top 10 beams from 97 candidates
Beam search step 10/10
Top 10 beams from 97 candidates
move one step: pose_idx = tensor([2, 0, 3, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 3, 2, 1], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-12.950', '0.000', '45.000']
  ROS      : x=-1.35 m  y=-1.03 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.354 m, y=-1.028 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.354 m  y=-1.028 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.354 m, y=-1.028 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.305 -0.870 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 17 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0017.pt
historical: 5013.0/16490
Beam search remain: 483 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 61 candidates
Beam search step 3/10
Top 10 beams from 95 candidates
Beam search step 4/10
Top 10 beams from 94 candidates
Beam search step 5/10
Top 10 beams from 95 candidates
Beam search step 6/10
Top 10 beams from 95 candidates
Beam search step 7/10
Top 10 beams from 95 candidates
Beam search step 8/10
Top 10 beams from 96 candidates
Beam search step 9/10
Top 10 beams from 95 candidates
Beam search step 10/10
Top 10 beams from 94 candidates
move one step: pose_idx = tensor([2, 1, 3, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 3, 2, 1], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-12.950', '0.000', '45.000']
  ROS      : x=-1.35 m  y=-1.03 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.354 m, y=-1.028 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.354 m  y=-1.028 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.354 m, y=-1.028 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.305 -0.870 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 18 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0018.pt
historical: 5011.0/16492
Beam search remain: 482 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 96 candidates
Beam search step 4/10
Top 10 beams from 94 candidates
Beam search step 5/10
Top 10 beams from 91 candidates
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
move one step: pose_idx = tensor([2, 1, 4, 2, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 4, 2, 1], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-3.650', '0.000', '45.000']
  ROS      : x=-0.42 m  y=-1.03 m  θ=45°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.424 m, y=-1.028 m, θ=45.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.424 m  y=-1.028 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.424 m, y=-1.028 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.410 -0.842 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 19 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0019.pt
historical: 4927.0/18417
Beam search remain: 481 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 69 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
Beam search step 4/10
Top 10 beams from 97 candidates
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
move one step: pose_idx = tensor([2, 1, 4, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 4, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-3.650', '0.000', '90.000']
  ROS      : x=-0.26 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.264 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.264 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.264 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.387 -0.775 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 20 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0020.pt
Processing pose 20...
Recomputing surface from TSDF…
==========current coverage: 0.21
historical: 2492.0/15581
Beam search remain: 480 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 71 candidates
Beam search step 3/10
Top 10 beams from 96 candidates
Beam search step 4/10
Top 10 beams from 98 candidates
Beam search step 5/10
Top 10 beams from 99 candidates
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
move one step: pose_idx = tensor([2, 0, 4, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 4, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-3.650', '0.000', '90.000']
  ROS      : x=-0.26 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.264 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.264 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.264 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.386 -0.775 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 21 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0021.pt
historical: 2411.0/14812
Beam search remain: 479 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 68 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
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
move one step: pose_idx = tensor([1, 0, 4, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 0, 4, 2, 2], device='cuda:0')
  MAGICIAN : ['-19.150', '13.430', '-3.650', '0.000', '90.000']
  ROS      : x=-0.26 m  y=-2.10 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.264 m, y=-2.100 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.264 m  y=-2.100 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.264 m, y=-2.100 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.410 -1.865 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 22 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0022.pt
historical: 2815.0/15761
Beam search remain: 478 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 68 candidates
Beam search step 3/10
Top 10 beams from 95 candidates
Beam search step 4/10
Top 10 beams from 98 candidates
Beam search step 5/10
Top 10 beams from 99 candidates
Beam search step 6/10
Top 10 beams from 98 candidates
Beam search step 7/10
Top 10 beams from 100 candidates
Beam search step 8/10
Top 10 beams from 100 candidates
Beam search step 9/10
Top 10 beams from 100 candidates
Beam search step 10/10
Top 10 beams from 100 candidates
move one step: pose_idx = tensor([1, 1, 4, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([1, 1, 4, 2, 2], device='cuda:0')
  MAGICIAN : ['-19.150', '14.430', '-3.650', '0.000', '90.000']
  ROS      : x=-0.26 m  y=-2.10 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.264 m, y=-2.100 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-0.264 m  y=-2.100 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.264 m, y=-2.100 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0162 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.407 -1.866 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'


ecuting: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 29 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0029.pt
historical: 3124.0/8256
Beam search remain: 471 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 48 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 92 candidates
Beam search step 5/10
Top 10 beams from 96 candidates
Beam search step 6/10
Top 10 beams from 95 candidates
Beam search step 7/10
Top 10 beams from 96 candidates
Beam search step 8/10
Top 10 beams from 95 candidates
Beam search step 9/10
Top 10 beams from 96 candidates
Beam search step 10/10
Top 10 beams from 95 candidates
move one step: pose_idx = tensor([2, 1, 5, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 5, 2, 3], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '5.650', '0.000', '135.000']
  ROS      : x=0.77 m  y=-0.88 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.768 m, y=-0.884 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=0.768 m  y=-0.884 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.768 m, y=-0.884 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.535 -0.861 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 30 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0030.pt
Processing pose 30...
==========current coverage: 0.31
historical: 3264.0/8806
Beam search remain: 470 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 49 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
Beam search step 4/10
Top 10 beams from 94 candidates
Beam search step 5/10
Top 10 beams from 96 candidates
Beam search step 6/10
Top 10 beams from 95 candidates
Beam search step 7/10
Top 10 beams from 94 candidates
Beam search step 8/10
Top 10 beams from 94 candidates
Beam search step 9/10
Top 10 beams from 96 candidates
Beam search step 10/10
Top 10 beams from 95 candidates
move one step: pose_idx = tensor([2, 1, 6, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 6, 2, 3], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '14.950', '0.000', '135.000']
  ROS      : x=1.70 m  y=-0.88 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.698 m, y=-0.884 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=1.698 m  y=-0.884 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.698 m, y=-0.884 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.426 -0.819 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 31 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0031.pt
historical: 2930.0/6972
Beam search remain: 469 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 57 candidates
Beam search step 3/10
Top 10 beams from 95 candidates
Beam search step 4/10
Top 10 beams from 96 candidates
Beam search step 5/10
Top 10 beams from 95 candidates
Beam search step 6/10
Top 10 beams from 94 candidates
Beam search step 7/10
Top 10 beams from 93 candidates
Beam search step 8/10
Top 10 beams from 94 candidates
Beam search step 9/10
Top 10 beams from 94 candidates
Beam search step 10/10
Top 10 beams from 94 candidates
move one step: pose_idx = tensor([3, 1, 6, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 6, 2, 3], device='cuda:0')
  MAGICIAN : ['2.650', '14.430', '14.950', '0.000', '135.000']
  ROS      : x=1.70 m  y=0.21 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.698 m, y=0.206 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=1.698 m  y=0.206 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.698 m, y=0.206 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.475 0.214 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 32 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0032.pt
historical: 3055.0/6853
Beam search remain: 468 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 70 candidates
Beam search step 3/10
Top 10 beams from 93 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 82 candidates
Beam search step 6/10
Top 10 beams from 86 candidates
Beam search step 7/10
Top 10 beams from 84 candidates
Beam search step 8/10
Top 10 beams from 81 candidates
Beam search step 9/10
Top 10 beams from 81 candidates
Beam search step 10/10
Top 10 beams from 83 candidates
move one step: pose_idx = tensor([3, 0, 6, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 6, 2, 3], device='cuda:0')
  MAGICIAN : ['2.650', '13.430', '14.950', '0.000', '135.000']
  ROS      : x=1.70 m  y=0.21 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.698 m, y=0.206 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=1.698 m  y=0.206 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.698 m, y=0.206 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.476 0.214 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 33 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0033.pt
historical: 3113.0/9369
Beam search remain: 467 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 68 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 81 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 89 candidates
Beam search step 7/10
Top 10 beams from 89 candidates
Beam search step 8/10
Top 10 beams from 89 candidates
Beam search step 9/10
Top 10 beams from 89 candidates
Beam search step 10/10
Top 10 beams from 89 candidates
move one step: pose_idx = tensor([2, 0, 6, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 6, 2, 3], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '14.950', '0.000', '135.000']
  ROS      : x=1.70 m  y=-0.88 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.698 m, y=-0.884 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=1.698 m  y=-0.884 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.698 m, y=-0.884 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.462 -0.686 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 34 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0034.pt
historical: 3097.0/9378
Beam search remain: 466 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 49 candidates
Beam search step 3/10
Top 10 beams from 80 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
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
move one step: pose_idx = tensor([2, 0, 7, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 7, 2, 3], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '24.250', '0.000', '135.000']
  ROS      : x=2.63 m  y=-0.88 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.628 m, y=-0.884 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=2.628 m  y=-0.884 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.628 m, y=-0.884 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 2.335 -0.741 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 35 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0035.pt
==========current coverage: 0.36
historical: 3244.0/9616
Beam search remain: 465 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 66 candidates
Beam search step 3/10
Top 10 beams from 85 candidates
Beam search step 4/10
Top 10 beams from 81 candidates
Beam search step 5/10
Top 10 beams from 86 candidates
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
move one step: pose_idx = tensor([2, 1, 7, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 7, 2, 3], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '24.250', '0.000', '135.000']
  ROS      : x=2.63 m  y=-0.88 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.628 m, y=-0.884 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=2.628 m  y=-0.884 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.628 m, y=-0.884 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 2.333 -0.741 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 36 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0036.pt
historical: 3257.0/9659
Beam search remain: 464 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 49 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 79 candidates
Beam search step 5/10
Top 10 beams from 79 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 80 candidates
Beam search step 8/10
Top 10 beams from 80 candidates
Beam search step 9/10
Top 10 beams from 80 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([2, 1, 7, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 7, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '24.250', '0.000', '90.000']
  ROS      : x=2.53 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.526 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=2.526 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.526 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 2.406 -0.708 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 37 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0037.pt
historical: 3320.0/9517
Beam search remain: 463 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 55 candidates
Beam search step 3/10
Top 10 beams from 79 candidates
Beam search step 4/10
Top 10 beams from 70 candidates
Beam search step 5/10
Top 10 beams from 71 candidates
Beam search step 6/10
Top 10 beams from 71 candidates
Beam search step 7/10
Top 10 beams from 71 candidates
Beam search step 8/10
Top 10 beams from 71 candidates
Beam search step 9/10
Top 10 beams from 72 candidates
Beam search step 10/10
Top 10 beams from 72 candidates
move one step: pose_idx = tensor([2, 0, 7, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 7, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '24.250', '0.000', '90.000']
  ROS      : x=2.53 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.526 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=2.526 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.526 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 2.406 -0.708 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 38 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0038.pt
historical: 3197.0/9126
Beam search remain: 462 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 48 candidates
Beam search step 3/10
Top 10 beams from 80 candidates
Beam search step 4/10
Top 10 beams from 75 candidates
Beam search step 5/10
Top 10 beams from 65 candidates
Beam search step 6/10
Top 10 beams from 60 candidates
Beam search step 7/10
Top 10 beams from 60 candidates
Beam search step 8/10
Top 10 beams from 60 candidates
Beam search step 9/10
Top 10 beams from 60 candidates
Beam search step 10/10
Top 10 beams from 60 candidates
move one step: pose_idx = tensor([2, 0, 6, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 6, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '14.950', '0.000', '90.000']
  ROS      : x=1.60 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.596 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=1.596 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.596 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.598 -0.719 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 39 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0039.pt
historical: 3310.0/8899
Beam search remain: 461 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 38 candidates
Beam search step 3/10
Top 10 beams from 84 candidates
Beam search step 4/10
Top 10 beams from 71 candidates
Beam search step 5/10
Top 10 beams from 72 candidates
Beam search step 6/10
Top 10 beams from 83 candidates
Beam search step 7/10
Top 10 beams from 78 candidates
Beam search step 8/10
Top 10 beams from 74 candidates
Beam search step 9/10
Top 10 beams from 70 candidates
Beam search step 10/10
Top 10 beams from 70 candidates
move one step: pose_idx = tensor([2, 0, 6, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 6, 3, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '14.950', '30.000', '90.000']
  ROS      : x=1.60 m  y=-1.01 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.596 m, y=-1.010 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=1.596 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.596 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: 1.600 -0.694 1.335
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 40 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0040.pt
Processing pose 40...
Recomputing surface from TSDF…
==========current coverage: 0.41
historical: 3606.0/7799
Beam search remain: 460 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 55 candidates
Beam search step 3/10
Top 10 beams from 79 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 74 candidates
Beam search step 6/10
Top 10 beams from 84 candidates
Beam search step 7/10
Top 10 beams from 80 candidates
Beam search step 8/10
Top 10 beams from 86 candidates
Beam search step 9/10
Top 10 beams from 86 candidates
Beam search step 10/10
Top 10 beams from 84 candidates
move one step: pose_idx = tensor([2, 0, 5, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 5, 3, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '5.650', '30.000', '90.000']
  ROS      : x=0.67 m  y=-1.01 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.666 m, y=-1.010 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=0.666 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.666 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: 0.650 -0.680 1.335
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 41 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0041.pt
historical: 3527.0/7361
Beam search remain: 459 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 47 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 80 candidates
Beam search step 5/10
Top 10 beams from 84 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 86 candidates
Beam search step 8/10
Top 10 beams from 84 candidates
Beam search step 9/10
Top 10 beams from 80 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([2, 0, 4, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 4, 3, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-3.650', '30.000', '90.000']
  ROS      : x=-0.26 m  y=-1.01 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.264 m, y=-1.010 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=-0.264 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.264 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: -0.269 -0.678 1.336
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 42 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0042.pt
historical: 3498.0/7296
Beam search remain: 458 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 49 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 83 candidates
Beam search step 5/10
Top 10 beams from 80 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 80 candidates
Beam search step 8/10
Top 10 beams from 78 candidates
Beam search step 9/10
Top 10 beams from 80 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([2, 0, 3, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 3, 3, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-12.950', '30.000', '90.000']
  ROS      : x=-1.19 m  y=-1.01 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.194 m, y=-1.010 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=-1.194 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.194 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: -1.187 -0.730 1.336
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 43 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0043.pt
historical: 3347.0/6312
Beam search remain: 457 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 55 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 77 candidates
Beam search step 5/10
Top 10 beams from 77 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 76 candidates
Beam search step 8/10
Top 10 beams from 75 candidates
Beam search step 9/10
Top 10 beams from 78 candidates
Beam search step 10/10
Top 10 beams from 75 candidates
move one step: pose_idx = tensor([2, 0, 3, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 3, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-12.950', '0.000', '90.000']
  ROS      : x=-1.19 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.194 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.194 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.194 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0116 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.190 -0.756 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 44 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0044.pt
historical: 3070.0/5319
Beam search remain: 456 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 40 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 87 candidates
Beam search step 6/10
Top 10 beams from 85 candidates
Beam search step 7/10
Top 10 beams from 86 candidates
Beam search step 8/10
Top 10 beams from 86 candidates
Beam search step 9/10
Top 10 beams from 86 candidates
Beam search step 10/10
Top 10 beams from 86 candidates
move one step: pose_idx = tensor([2, 1, 3, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 3, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-12.950', '0.000', '90.000']
  ROS      : x=-1.19 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.194 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.194 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.194 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0116 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.188 -0.755 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 45 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0045.pt
==========current coverage: 0.46
historical: 3080.0/5300
Beam search remain: 455 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 40 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 84 candidates
Beam search step 5/10
Top 10 beams from 82 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 80 candidates
Beam search step 8/10
Top 10 beams from 80 candidates
Beam search step 9/10
Top 10 beams from 80 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([2, 1, 2, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 2, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-22.250', '0.000', '90.000']
  ROS      : x=-2.12 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.124 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-2.124 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.124 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -2.104 -0.759 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 46 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0046.pt
historical: 3247.0/5333
Beam search remain: 454 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 56 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 79 candidates
Beam search step 5/10
Top 10 beams from 79 candidates
Beam search step 6/10
Top 10 beams from 77 candidates
Beam search step 7/10
Top 10 beams from 77 candidates
Beam search step 8/10
Top 10 beams from 77 candidates
Beam search step 9/10
Top 10 beams from 75 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([2, 0, 2, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 2, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-22.250', '0.000', '90.000']
  ROS      : x=-2.12 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.124 m, y=-1.010 m, θ=90.0°, head_tilt=-0.0°)
[navigate_to] → x=-2.124 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.124 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -2.105 -0.759 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 47 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0047.pt
historical: 3040.0/4832
Beam search remain: 453 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 49 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 84 candidates
Beam search step 5/10
Top 10 beams from 80 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 80 candidates
Beam search step 8/10
Top 10 beams from 80 candidates
Beam search step 9/10
Top 10 beams from 80 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([2, 0, 1, 2, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 1, 2, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-31.550', '0.000', '90.000']
  ROS      : x=-3.05 m  y=-1.01 m  θ=90°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : s
[MAGICIAN] Pose tensor([2, 0, 1, 2, 2], device='cuda:0') passée (exclue pour ce run).
historical: 2998.0/4787
Beam search remain: 453 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 41 candidates
Beam search step 3/10
Top 10 beams from 83 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 82 candidates
Beam search step 6/10
Top 10 beams from 85 candidates
Beam search step 7/10
Top 10 beams from 87 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 88 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([2, 0, 2, 1, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 2, 1, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '13.430', '-22.250', '-30.000', '90.000']
  ROS      : x=-2.12 m  y=-1.01 m  θ=90°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.124 m, y=-1.010 m, θ=90.0°, head_tilt=30.0°)
[navigate_to] → x=-2.124 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.124 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: -2.106 -0.810 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 49 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0049.pt
historical: 2531.0/3687
Beam search remain: 452 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 54 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 76 candidates
Beam search step 5/10
Top 10 beams from 77 candidates
Beam search step 6/10
Top 10 beams from 83 candidates
Beam search step 7/10
Top 10 beams from 85 candidates
Beam search step 8/10
Top 10 beams from 83 candidates
Beam search step 9/10
Top 10 beams from 81 candidates
Beam search step 10/10
Top 10 beams from 81 candidates
move one step: pose_idx = tensor([2, 1, 2, 1, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 2, 1, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-22.250', '-30.000', '90.000']
  ROS      : x=-2.12 m  y=-1.01 m  θ=90°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-2.124 m, y=-1.010 m, θ=90.0°, head_tilt=30.0°)
[navigate_to] → x=-2.124 m  y=-1.010 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-2.124 m, y=-1.010 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: -2.108 -0.811 1.429
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 50 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_18h33/frame_0050.pt
Processing pose 50...
==========current coverage: 0.5
historical: 2366.0/3323
Beam search remain: 451 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 48 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 87 candidates
Beam search step 6/10
Top 10 beams from 91 candidates
Beam search step 7/10
Top 10 beams from 94 candidates
Beam search step 8/10
Top 10 beams from 96 candidates
Beam search step 9/10
Top 10 beams from 96 candidates
Beam search step 10/10
Top 10 beams from 96 candidates
move one step: pose_idx = tensor([2, 1, 1, 1, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 1, 1, 2], device='cuda:0')
  MAGICIAN : ['-8.250', '14.430', '-31.550', '-30.000', '90.000']
  ROS      : x=-3.05 m  y=-1.01 m  θ=90°  tilt=30°
============================================================