
Cause arret : coincé dans un oculoir un peu large tout de meme et tout deplacement echoue à la fin.
-> implementation d'un fix le 20 05

Question sur les deplacements de magician parfois des deplecments de mafician qui sont differents sont les memes pour tiago il ne boug epas et ca dit direction suess.



	Valeur
Mur gauche (X_mag+)	+2.67 m → nav max +2.17 m
Mur droit (X_mag−)	−3.78 m → nav min −3.28 m
Mur derrière (Z_mag−)	−5.24 m → nav min −4.74 m
Mur devant (Z_mag+)	+5.06 m → nav max +4.56 m
Start index	[2, 0, 5] — X_mag ≈ −0.55 m, Z_mag ≈ +0.43 m




Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([2, 0, 5, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 5, 2, 3], device='cuda:0')
  MAGICIAN : ['-5.550', '13.430', '3.750', '0.000', '135.000']
  ROS      : x=0.58 m  y=-0.61 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.578 m, y=-0.614 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=0.578 m  y=-0.614 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.578 m, y=-0.614 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 0, 5, 2, 3], device='cuda:0') — blacklistée (idx + base (-5.55, 13.43, 135.0)).
historical: 2007.0/7122
Beam search remain: 492 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 57 candidates
Beam search step 3/10
Top 10 beams from 91 candidates
Beam search step 4/10
Top 10 beams from 87 candidates
Beam search step 5/10
Top 10 beams from 86 candidates
Beam search step 6/10
Top 10 beams from 82 candidates
Beam search step 7/10
Top 10 beams from 80 candidates
Beam search step 8/10
Top 10 beams from 80 candidates
Beam search step 9/10
Top 10 beams from 80 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([3, 1, 5, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 5, 2, 3], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '3.750', '0.000', '135.000']
  ROS      : x=0.58 m  y=0.48 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.578 m, y=0.476 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=0.578 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.578 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.304 0.516 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 10 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0010.pt
[LiveView] 31,789 points — pose 10
Processing pose 10...
==========current coverage: 0.1
historical: 1636.0/3265
Beam search remain: 491 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 65 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 82 candidates
Beam search step 5/10
Top 10 beams from 82 candidates
Beam search step 6/10
Top 10 beams from 74 candidates
Beam search step 7/10
Top 10 beams from 73 candidates
Beam search step 8/10
Top 10 beams from 72 candidates
Beam search step 9/10
Top 10 beams from 72 candidates
Beam search step 10/10
Top 10 beams from 72 candidates
move one step: pose_idx = tensor([2, 1, 5, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 1, 5, 2, 3], device='cuda:0')
  MAGICIAN : ['-5.550', '14.430', '3.750', '0.000', '135.000']
  ROS      : x=0.58 m  y=-0.61 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.578 m, y=-0.614 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=0.578 m  y=-0.614 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.578 m, y=-0.614 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([2, 1, 5, 2, 3], device='cuda:0') — blacklistée (idx + base (-5.55, 14.43, 135.0)).
Processing pose 10...
==========current coverage: 0.1
historical: 1638.0/3261
Beam search remain: 491 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 54 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 85 candidates
Beam search step 5/10
Top 10 beams from 85 candidates
Beam search step 6/10
Top 10 beams from 84 candidates
Beam search step 7/10
Top 10 beams from 84 candidates
Beam search step 8/10
Top 10 beams from 84 candidates
Beam search step 9/10
Top 10 beams from 84 candidates
Beam search step 10/10
Top 10 beams from 84 candidates
move one step: pose_idx = tensor([3, 1, 6, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 6, 2, 3], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '13.050', '0.000', '135.000']
  ROS      : x=1.51 m  y=0.48 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.508 m, y=0.476 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=1.508 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.508 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.237 0.550 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 11 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0011.pt
[LiveView] 33,058 points — pose 11
historical: 1676.0/3514
Beam search remain: 490 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 56 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 85 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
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
move one step: pose_idx = tensor([3, 0, 6, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 6, 2, 3], device='cuda:0')
  MAGICIAN : ['5.350', '13.430', '13.050', '0.000', '135.000']
  ROS      : x=1.51 m  y=0.48 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : s
[MAGICIAN] Pose tensor([3, 0, 6, 2, 3], device='cuda:0') passée (exclue pour ce run).
historical: 1690.0/3503
Beam search remain: 490 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 49 candidates
Beam search step 3/10
Top 10 beams from 84 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
Beam search step 5/10
Top 10 beams from 85 candidates
Beam search step 6/10
Top 10 beams from 85 candidates
Beam search step 7/10
Top 10 beams from 83 candidates
Beam search step 8/10
Top 10 beams from 84 candidates
Beam search step 9/10
Top 10 beams from 84 candidates
Beam search step 10/10
Top 10 beams from 84 candidates
move one step: pose_idx = tensor([3, 1, 7, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 7, 2, 3], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '22.350', '0.000', '135.000']
  ROS      : x=2.44 m  y=0.48 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.438 m, y=0.476 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=2.438 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.438 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 2.210 0.501 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 13 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0013.pt
[LiveView] 34,110 points — pose 13
historical: 1826.0/4642
Beam search remain: 489 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 56 candidates
Beam search step 3/10
Top 10 beams from 88 candidates
Beam search step 4/10
Top 10 beams from 85 candidates
Beam search step 5/10
Top 10 beams from 85 candidates
Beam search step 6/10
Top 10 beams from 85 candidates
Beam search step 7/10
Top 10 beams from 85 candidates
Beam search step 8/10
Top 10 beams from 84 candidates
Beam search step 9/10
Top 10 beams from 82 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([3, 0, 7, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 7, 2, 3], device='cuda:0')
  MAGICIAN : ['5.350', '13.430', '22.350', '0.000', '135.000']
  ROS      : x=2.44 m  y=0.48 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=2.438 m, y=0.476 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=2.438 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=2.438 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 7, 2, 3], device='cuda:0') — blacklistée (idx + base (5.35, 13.43, 135.0)).
historical: 1836.0/4698
Beam search remain: 489 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 46 candidates
Beam search step 3/10
Top 10 beams from 84 candidates
Beam search step 4/10
Top 10 beams from 84 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 87 candidates
Beam search step 7/10
Top 10 beams from 89 candidates
Beam search step 8/10
Top 10 beams from 89 candidates
Beam search step 9/10
Top 10 beams from 89 candidates
Beam search step 10/10
Top 10 beams from 89 candidates
move one step: pose_idx = tensor([3, 1, 8, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 8, 2, 3], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '31.650', '0.000', '135.000']
  ROS      : x=3.37 m  y=0.48 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=3.368 m, y=0.476 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=3.368 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=3.368 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 3.151 0.486 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 14 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0014.pt
[LiveView] 35,643 points — pose 14
historical: 1732.0/2734
Beam search remain: 488 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 45 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 88 candidates
Beam search step 7/10
Top 10 beams from 87 candidates
Beam search step 8/10
Top 10 beams from 88 candidates
Beam search step 9/10
Top 10 beams from 88 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([3, 1, 8, 2, 4], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 8, 2, 4], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '31.650', '0.000', '180.000']
  ROS      : x=3.35 m  y=0.64 m  θ=180°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=3.350 m, y=0.636 m, θ=180.0°, head_tilt=-0.0°)
[navigate_to] → x=3.350 m  y=0.636 m  θ=180.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=3.350 m, y=0.636 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 1, 8, 2, 4], device='cuda:0') — blacklistée (idx + base (5.35, 14.43, 180.0)).
historical: 1726.0/2715
Beam search remain: 488 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 33 candidates
Beam search step 3/10
Top 10 beams from 72 candidates
Beam search step 4/10
Top 10 beams from 70 candidates
Beam search step 5/10
Top 10 beams from 70 candidates
Beam search step 6/10
Top 10 beams from 73 candidates
Beam search step 7/10
Top 10 beams from 79 candidates
Beam search step 8/10
Top 10 beams from 81 candidates
Beam search step 9/10
Top 10 beams from 79 candidates
Beam search step 10/10
Top 10 beams from 79 candidates
move one step: pose_idx = tensor([4, 1, 8, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([4, 1, 8, 2, 3], device='cuda:0')
  MAGICIAN : ['16.250', '14.430', '31.650', '0.000', '135.000']
  ROS      : x=3.37 m  y=1.57 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : s
[MAGICIAN] Pose tensor([4, 1, 8, 2, 3], device='cuda:0') passée (exclue pour ce run).
==========current coverage: 0.13
historical: 1735.0/2714
Beam search remain: 488 steps
Beam search step 1/10
Top 4 beams from 4 candidates
Beam search step 2/10
Top 10 beams from 25 candidates
Beam search step 3/10
Top 10 beams from 62 candidates
Beam search step 4/10
Top 10 beams from 61 candidates
Beam search step 5/10
Top 10 beams from 62 candidates
Beam search step 6/10
Top 10 beams from 64 candidates
Beam search step 7/10
Top 10 beams from 63 candidates
Beam search step 8/10
Top 10 beams from 68 candidates
Beam search step 9/10
Top 10 beams from 79 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([3, 1, 9, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 9, 2, 3], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '40.950', '0.000', '135.000']
  ROS      : x=4.30 m  y=0.48 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.298 m, y=0.476 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=4.298 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.298 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 4.072 0.473 1.392
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 16 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0016.pt
[LiveView] 36,900 points — pose 16
historical: 1772.0/2327
Beam search remain: 487 steps
Beam search step 1/10
Top 4 beams from 4 candidates
Beam search step 2/10
Top 10 beams from 23 candidates
Beam search step 3/10
Top 10 beams from 69 candidates
Beam search step 4/10
Top 10 beams from 69 candidates
Beam search step 5/10
Top 10 beams from 74 candidates
Beam search step 6/10
Top 10 beams from 74 candidates
Beam search step 7/10
Top 10 beams from 75 candidates
Beam search step 8/10
Top 10 beams from 75 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 72 candidates
move one step: pose_idx = tensor([4, 1, 9, 2, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([4, 1, 9, 2, 3], device='cuda:0')
  MAGICIAN : ['16.250', '14.430', '40.950', '0.000', '135.000']
  ROS      : x=4.30 m  y=1.57 m  θ=135°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.298 m, y=1.566 m, θ=135.0°, head_tilt=-0.0°)
[navigate_to] → x=4.298 m  y=1.566 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.298 m, y=1.566 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([4, 1, 9, 2, 3], device='cuda:0') — blacklistée (idx + base (16.25, 14.43, 135.0)).
historical: 1763.0/2285
Beam search remain: 487 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 15 candidates
Beam search step 3/10
Top 10 beams from 57 candidates
Beam search step 4/10
Top 10 beams from 51 candidates
Beam search step 5/10
Top 10 beams from 54 candidates
Beam search step 6/10
Top 10 beams from 54 candidates
Beam search step 7/10
Top 10 beams from 65 candidates
Beam search step 8/10
Top 10 beams from 77 candidates
Beam search step 9/10
Top 10 beams from 76 candidates
Beam search step 10/10
Top 10 beams from 74 candidates
move one step: pose_idx = tensor([3, 1, 9, 3, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 9, 3, 3], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '40.950', '30.000', '135.000']
  ROS      : x=4.30 m  y=0.48 m  θ=135°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.298 m, y=0.476 m, θ=135.0°, head_tilt=-30.0°)
[navigate_to] → x=4.298 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.298 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: 4.052 0.492 1.335
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 17 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0017.pt
[LiveView] 38,001 points — pose 17
historical: 1893.0/2736
Beam search remain: 486 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 14 candidates
Beam search step 3/10
Top 10 beams from 61 candidates
Beam search step 4/10
Top 10 beams from 55 candidates
Beam search step 5/10
Top 10 beams from 53 candidates
Beam search step 6/10
Top 10 beams from 62 candidates
Beam search step 7/10
Top 10 beams from 77 candidates
Beam search step 8/10
Top 10 beams from 76 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 75 candidates
move one step: pose_idx = tensor([3, 1, 8, 3, 3], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 8, 3, 3], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '31.650', '30.000', '135.000']
  ROS      : x=3.37 m  y=0.48 m  θ=135°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=3.368 m, y=0.476 m, θ=135.0°, head_tilt=-30.0°)
[navigate_to] → x=3.368 m  y=0.476 m  θ=135.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=3.368 m, y=0.476 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 1, 8, 3, 3], device='cuda:0') — blacklistée (idx + base (5.35, 14.43, 135.0)).
historical: 1866.0/2733
Beam search remain: 486 steps
Beam search step 1/10
Top 1 beams from 1 candidates
Beam search step 2/10
Top 7 beams from 7 candidates
Beam search step 3/10
Top 10 beams from 49 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 79 candidates
Beam search step 6/10
Top 10 beams from 79 candidates
Beam search step 7/10
Top 10 beams from 73 candidates
Beam search step 8/10
Top 10 beams from 73 candidates
Beam search step 9/10
Top 10 beams from 71 candidates
Beam search step 10/10
Top 10 beams from 70 candidates
move one step: pose_idx = tensor([3, 1, 9, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 9, 3, 2], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '40.950', '30.000', '90.000']
  ROS      : x=4.20 m  y=0.35 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.196 m, y=0.350 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=4.196 m  y=0.350 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.196 m, y=0.350 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5292 rad (commande=-0.5236)
[capture_fk] FK_OK: 4.227 0.633 1.335
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 18 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0018.pt
[LiveView] 39,274 points — pose 18
historical: 1891.0/2968
Beam search remain: 485 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 36 candidates
Beam search step 3/10
Top 10 beams from 77 candidates
Beam search step 4/10
Top 10 beams from 78 candidates
Beam search step 5/10
Top 10 beams from 79 candidates
Beam search step 6/10
Top 10 beams from 73 candidates
Beam search step 7/10
Top 10 beams from 74 candidates
Beam search step 8/10
Top 10 beams from 71 candidates
Beam search step 9/10
Top 10 beams from 70 candidates
Beam search step 10/10
Top 10 beams from 70 candidates
move one step: pose_idx = tensor([3, 1, 8, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 8, 3, 2], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '31.650', '30.000', '90.000']
  ROS      : x=3.27 m  y=0.35 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=3.266 m, y=0.350 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=3.266 m  y=0.350 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=3.266 m, y=0.350 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 1, 8, 3, 2], device='cuda:0') — blacklistée (idx + base (5.35, 14.43, 90.0)).
historical: 1922.0/2964
Beam search remain: 485 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 18 candidates
Beam search step 3/10
Top 10 beams from 68 candidates
Beam search step 4/10
Top 10 beams from 70 candidates
Beam search step 5/10
Top 10 beams from 69 candidates
Beam search step 6/10
Top 10 beams from 71 candidates
Beam search step 7/10
Top 10 beams from 68 candidates
Beam search step 8/10
Top 10 beams from 67 candidates
Beam search step 9/10
Top 10 beams from 64 candidates
Beam search step 10/10
Top 10 beams from 66 candidates
move one step: pose_idx = tensor([3, 0, 9, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 9, 3, 2], device='cuda:0')
  MAGICIAN : ['5.350', '13.430', '40.950', '30.000', '90.000']
  ROS      : x=4.20 m  y=0.35 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.196 m, y=0.350 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=4.196 m  y=0.350 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.196 m, y=0.350 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: 4.226 0.634 1.335
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 19 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0019.pt
[LiveView] 39,379 points — pose 19
historical: 1894.0/2937
Beam search remain: 484 steps
Beam search step 1/10
Top 5 beams from 5 candidates
Beam search step 2/10
Top 10 beams from 29 candidates
Beam search step 3/10
Top 10 beams from 72 candidates
Beam search step 4/10
Top 10 beams from 68 candidates
Beam search step 5/10
Top 10 beams from 70 candidates
Beam search step 6/10
Top 10 beams from 68 candidates
Beam search step 7/10
Top 10 beams from 67 candidates
Beam search step 8/10
Top 10 beams from 64 candidates
Beam search step 9/10
Top 10 beams from 64 candidates
Beam search step 10/10
Top 10 beams from 64 candidates
move one step: pose_idx = tensor([3, 0, 8, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 8, 3, 2], device='cuda:0')
  MAGICIAN : ['5.350', '13.430', '31.650', '30.000', '90.000']
  ROS      : x=3.27 m  y=0.35 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=3.266 m, y=0.350 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=3.266 m  y=0.350 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=3.266 m, y=0.350 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 8, 3, 2], device='cuda:0') — blacklistée (idx + base (5.35, 13.43, 90.0)).
historical: 1940.0/2974
Beam search remain: 484 steps
Beam search step 1/10
Top 2 beams from 2 candidates
Beam search step 2/10
Top 10 beams from 14 candidates
Beam search step 3/10
Top 10 beams from 70 candidates
Beam search step 4/10
Top 10 beams from 67 candidates
Beam search step 5/10
Top 10 beams from 76 candidates
Beam search step 6/10
Top 10 beams from 75 candidates
Beam search step 7/10
Top 10 beams from 73 candidates
Beam search step 8/10
Top 10 beams from 75 candidates
Beam search step 9/10
Top 10 beams from 74 candidates
Beam search step 10/10
Top 10 beams from 74 candidates
move one step: pose_idx = tensor([4, 0, 9, 3, 2], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([4, 0, 9, 3, 2], device='cuda:0')
  MAGICIAN : ['16.250', '13.430', '40.950', '30.000', '90.000']
  ROS      : x=4.20 m  y=1.44 m  θ=90°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.196 m, y=1.440 m, θ=90.0°, head_tilt=-30.0°)
[navigate_to] → x=4.196 m  y=1.440 m  θ=90.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.196 m, y=1.440 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([4, 0, 9, 3, 2], device='cuda:0') — blacklistée (idx + base (16.25, 13.43, 90.0)).
historical: 1872.0/2928
Beam search remain: 484 steps
Beam search step 1/10
Top 1 beams from 1 candidates
Beam search step 2/10
Top 7 beams from 7 candidates
Beam search step 3/10
Top 10 beams from 48 candidates
Beam search step 4/10
Top 10 beams from 76 candidates
Beam search step 5/10
Top 10 beams from 77 candidates
Beam search step 6/10
Top 10 beams from 76 candidates
Beam search step 7/10
Top 10 beams from 74 candidates
Beam search step 8/10
Top 10 beams from 72 candidates
Beam search step 9/10
Top 10 beams from 77 candidates
Beam search step 10/10
Top 10 beams from 74 candidates
move one step: pose_idx = tensor([3, 0, 9, 3, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 9, 3, 1], device='cuda:0')
  MAGICIAN : ['5.350', '13.430', '40.950', '30.000', '45.000']
  ROS      : x=4.04 m  y=0.33 m  θ=45°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.036 m, y=0.332 m, θ=45.0°, head_tilt=-30.0°)
[navigate_to] → x=4.036 m  y=0.332 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.036 m, y=0.332 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: 4.250 0.597 1.335
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 20 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0020.pt
[LiveView] 39,616 points — pose 20
Processing pose 20...
Recomputing surface from TSDF…
==========current coverage: 0.18
historical: 3725.0/6834
Beam search remain: 483 steps
Beam search step 1/10
Top 6 beams from 6 candidates
Beam search step 2/10
Top 10 beams from 35 candidates
Beam search step 3/10
Top 10 beams from 72 candidates
Beam search step 4/10
Top 10 beams from 75 candidates
Beam search step 5/10
Top 10 beams from 76 candidates
Beam search step 6/10
Top 10 beams from 74 candidates
Beam search step 7/10
Top 10 beams from 72 candidates
Beam search step 8/10
Top 10 beams from 77 candidates
Beam search step 9/10
Top 10 beams from 72 candidates
Beam search step 10/10
Top 10 beams from 72 candidates
move one step: pose_idx = tensor([3, 0, 8, 3, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 8, 3, 1], device='cuda:0')
  MAGICIAN : ['5.350', '13.430', '31.650', '30.000', '45.000']
  ROS      : x=3.11 m  y=0.33 m  θ=45°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter :  
[MagicianBridge] Goal converti : TiagoGoal(x=3.106 m, y=0.332 m, θ=45.0°, head_tilt=-30.0°)
[navigate_to] → x=3.106 m  y=0.332 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=3.106 m, y=0.332 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 0, 8, 3, 1], device='cuda:0') — blacklistée (idx + base (5.35, 13.43, 45.0)).
Processing pose 20...
Recomputing surface from TSDF…
==========current coverage: 0.18
historical: 3695.0/6809
Beam search remain: 483 steps
Beam search step 1/10
Top 3 beams from 3 candidates
Beam search step 2/10
Top 10 beams from 17 candidates
Beam search step 3/10
Top 10 beams from 60 candidates
Beam search step 4/10
Top 10 beams from 68 candidates
Beam search step 5/10
Top 10 beams from 71 candidates
Beam search step 6/10
Top 10 beams from 69 candidates
Beam search step 7/10
Top 10 beams from 61 candidates
Beam search step 8/10
Top 10 beams from 68 candidates
Beam search step 9/10
Top 10 beams from 61 candidates
Beam search step 10/10
Top 10 beams from 59 candidates
move one step: pose_idx = tensor([3, 1, 9, 3, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 9, 3, 1], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '40.950', '30.000', '45.000']
  ROS      : x=4.04 m  y=0.33 m  θ=45°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.036 m, y=0.332 m, θ=45.0°, head_tilt=-30.0°)
[navigate_to] → x=4.036 m  y=0.332 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.036 m, y=0.332 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.5307 rad (commande=-0.5236)
[capture_fk] FK_OK: 4.250 0.599 1.335
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 21 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/output_real/20_05_17h34/frame_0021.pt
[LiveView] 39,493 points — pose 21
historical: 3671.0/6772
Beam search remain: 482 steps
Beam search step 1/10
Top 4 beams from 4 candidates
Beam search step 2/10
Top 10 beams from 19 candidates
Beam search step 3/10
Top 10 beams from 61 candidates
Beam search step 4/10
Top 10 beams from 58 candidates
Beam search step 5/10
Top 10 beams from 60 candidates
Beam search step 6/10
Top 10 beams from 59 candidates
Beam search step 7/10
Top 10 beams from 58 candidates
Beam search step 8/10
Top 10 beams from 59 candidates
Beam search step 9/10
Top 10 beams from 59 candidates
Beam search step 10/10
Top 10 beams from 54 candidates
move one step: pose_idx = tensor([3, 1, 8, 3, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 1, 8, 3, 1], device='cuda:0')
  MAGICIAN : ['5.350', '14.430', '31.650', '30.000', '45.000']
  ROS      : x=3.11 m  y=0.33 m  θ=45°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=3.106 m, y=0.332 m, θ=45.0°, head_tilt=-30.0°)
[navigate_to] → x=3.106 m  y=0.332 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=3.106 m, y=0.332 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([3, 1, 8, 3, 1], device='cuda:0') — blacklistée (idx + base (5.35, 14.43, 45.0)).
historical: 3634.0/6740
Beam search remain: 482 steps
Beam search step 1/10
Top 1 beams from 1 candidates
Beam search step 2/10
Top 7 beams from 7 candidates
Beam search step 3/10
Top 10 beams from 46 candidates
Beam search step 4/10
Top 10 beams from 75 candidates
Beam search step 5/10
Top 10 beams from 83 candidates
Beam search step 6/10
Top 10 beams from 87 candidates
Beam search step 7/10
Top 10 beams from 86 candidates
Beam search step 8/10
Top 10 beams from 80 candidates
Beam search step 9/10
Top 10 beams from 83 candidates
Beam search step 10/10
Top 10 beams from 81 candidates
move one step: pose_idx = tensor([4, 1, 9, 3, 1], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([4, 1, 9, 3, 1], device='cuda:0')
  MAGICIAN : ['16.250', '14.430', '40.950', '30.000', '45.000']
  ROS      : x=4.04 m  y=1.42 m  θ=45°  tilt=-30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=4.036 m, y=1.422 m, θ=45.0°, head_tilt=-30.0°)
[navigate_to] → x=4.036 m  y=1.422 m  θ=45.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=4.036 m, y=1.422 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([4, 1, 9, 3, 1], device='cuda:0') — blacklistée (idx + base (16.25, 14.43, 45.0)).
historical: 3631.0/6744
Beam search remain: 482 steps
Beam search step 1/10
No valid candidates found!
No valid trajectory found — toutes les poses accessibles sont épuisées.
Coverage Evolution: [0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.02, 0.03, 0.04, 0.04, 0.04, 0.05, 0.05, 0.06, 0.06, 0.07, 0.07, 0.08, 0.09, 0.09, 0.1, 0.1, 0.11, 0.11, 0.12, 0.12, 0.13, 0.13, 0.13, 0.14, 0.14, 0.15, 0.15, 0.16, 0.16, 0.17, 0.17, 0.17, 0.18, 0.18, 0.19, 0.19, 0.19]

============================================================
MAGICIAN TERMINÉ
============================================================
  Poses visitées   : 19
  Points cloud     : 312343
  Couverture finale: 0.190

Résumé sauvegardé : output_real/20_05_17h34/real_run_summary.json

Fermeture connexion SSH…
Disconnected.
Traceback (most recent call last):
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 569, in <module>
    main()
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 561, in main
    _auto_generate_3d(scan_log, args.output_dir)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 238, in _auto_generate_3d
    from refusion_hires import refusion, make_mesh as _make_mesh
  File "/home/tiago/Bureau/Magician_for_tiago/tools/refusion_hires.py", line 60, in <module>
    max_tilt_deg: float | None = None,
TypeError: unsupported operand type(s) for |: 'type' and 'NoneType'
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ 