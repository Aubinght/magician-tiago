
============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 4, 2, 0], device='cuda:0')
  MAGICIAN : ['2.707', '13.430', '-8.752', '0.000', '0.000']
  ROS      : x=-1.06 m  y=0.17 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.060 m, y=0.169 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.060 m  y=0.169 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.060 m, y=0.169 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -0.804 0.301 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 3 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0003.pt
[TSDF snap] 4995 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/tsdf_snapshots/tsdf_step_0003.ply
historical: 216.0/1025
[ImagGauss] step 0003 — 1025 pts | opc_moy=0.648 | unseen=809/1025 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0003.ply
Beam search remain: 497 steps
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
Top 10 beams from 82 candidates
move one step: pose_idx = tensor([2, 0, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([2, 0, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['2.707', '13.430', '-11.807', '0.000', '0.000']
  ROS      : x=-1.37 m  y=0.17 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.366 m, y=0.169 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.366 m  y=0.169 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.366 m, y=0.169 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.129 0.314 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 4 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0004.pt
historical: 234.0/1087
[ImagGauss] step 0004 — 1087 pts | opc_moy=0.674 | unseen=853/1087 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0004.ply
Beam search remain: 496 steps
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
Top 10 beams from 85 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([3, 0, 3, 2, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 3, 2, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '-11.807', '0.000', '0.000']
  ROS      : x=-1.37 m  y=0.46 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.366 m, y=0.462 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=-1.366 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.366 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: -1.114 0.508 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 5 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0005.pt
==========current coverage: 0.004702194357366771
historical: 254.0/912
[ImagGauss] step 0005 — 912 pts | opc_moy=0.663 | unseen=658/912 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0005.ply
Beam search remain: 495 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 89 candidates
Beam search step 4/10
Top 10 beams from 89 candidates
Beam search step 5/10
Top 10 beams from 88 candidates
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
move one step: pose_idx = tensor([3, 0, 3, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 3, 1, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '-11.807', '-30.000', '0.000']
  ROS      : x=-1.37 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.366 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-1.366 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.366 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: -1.166 0.511 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 6 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0006.pt
[TSDF snap] 8358 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/tsdf_snapshots/tsdf_step_0006.ply
historical: 747.0/2340
[ImagGauss] step 0006 — 2340 pts | opc_moy=0.640 | unseen=1593/2340 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0006.ply
Beam search remain: 494 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 62 candidates
Beam search step 3/10
Top 10 beams from 88 candidates
Beam search step 4/10
Top 10 beams from 87 candidates
Beam search step 5/10
Top 10 beams from 84 candidates
Beam search step 6/10
Top 10 beams from 83 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([3, 0, 4, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 4, 1, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '-8.752', '-30.000', '0.000']
  ROS      : x=-1.06 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-1.060 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-1.060 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-1.060 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.959 0.557 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 7 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0007.pt
historical: 751.0/1534
[ImagGauss] step 0007 — 1534 pts | opc_moy=0.624 | unseen=783/1534 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0007.ply
Beam search remain: 493 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 60 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
Beam search step 4/10
Top 10 beams from 86 candidates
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
move one step: pose_idx = tensor([3, 0, 5, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 5, 1, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '-5.697', '-30.000', '0.000']
  ROS      : x=-0.75 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.755 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-0.755 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.755 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: -0.656 0.592 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 8 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0008.pt
historical: 320.0/624
[ImagGauss] step 0008 — 624 pts | opc_moy=0.655 | unseen=304/624 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0008.ply
Beam search remain: 492 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 61 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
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
move one step: pose_idx = tensor([3, 0, 6, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 6, 1, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '-2.641', '-30.000', '0.000']
  ROS      : x=-0.45 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.449 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-0.449 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.449 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.346 0.586 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 9 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0009.pt
[TSDF snap] 11239 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/tsdf_snapshots/tsdf_step_0009.ply
historical: 286.0/546
[ImagGauss] step 0009 — 546 pts | opc_moy=0.637 | unseen=260/546 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0009.ply
Beam search remain: 491 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 61 candidates
Beam search step 3/10
Top 10 beams from 86 candidates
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
move one step: pose_idx = tensor([3, 0, 7, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 7, 1, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '0.414', '-30.000', '0.000']
  ROS      : x=-0.14 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=-0.144 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=-0.144 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=-0.144 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: -0.056 0.553 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 10 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0010.pt
Processing pose 10...
==========current coverage: 0.008620689655172414
historical: 180.0/340
[ImagGauss] step 0010 — 340 pts | opc_moy=0.656 | unseen=160/340 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0010.ply
Beam search remain: 490 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 61 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 87 candidates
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
move one step: pose_idx = tensor([3, 0, 8, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 8, 1, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '3.469', '-30.000', '0.000']
  ROS      : x=0.16 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.162 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=0.162 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.162 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5183 rad (commande=0.5236)
[capture_fk] FK_OK: 0.268 0.536 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 11 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0011.pt
historical: 214.0/417
[ImagGauss] step 0011 — 417 pts | opc_moy=0.612 | unseen=203/417 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0011.ply
Beam search remain: 489 steps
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
Top 10 beams from 90 candidates
Beam search step 7/10
Top 10 beams from 90 candidates
Beam search step 8/10
Top 10 beams from 90 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 90 candidates
move one step: pose_idx = tensor([3, 0, 9, 1, 0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([3, 0, 9, 1, 0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '6.524', '-30.000', '0.000']
  ROS      : x=0.47 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.467 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=0.467 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.467 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 0.580 0.534 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 12 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0012.pt
[TSDF snap] 14095 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/tsdf_snapshots/tsdf_step_0012.ply
historical: 177.0/340
[ImagGauss] step 0012 — 340 pts | opc_moy=0.576 | unseen=163/340 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0012.ply
Beam search remain: 488 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 90 candidates
Beam search step 4/10
Top 10 beams from 88 candidates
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
move one step: pose_idx = tensor([ 3,  0, 10,  1,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 3,  0, 10,  1,  0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '9.579', '-30.000', '0.000']
  ROS      : x=0.77 m  y=0.46 m  θ=0°  tilt=30°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.773 m, y=0.462 m, θ=0.0°, head_tilt=30.0°)
[navigate_to] → x=0.773 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.773 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a 0.5198 rad (commande=0.5236)
[capture_fk] FK_OK: 0.880 0.514 1.430
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 13 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0013.pt
historical: 67.0/80
[ImagGauss] step 0013 — 80 pts | opc_moy=0.555 | unseen=13/80 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0013.ply
Beam search remain: 487 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 89 candidates
Beam search step 4/10
Top 10 beams from 85 candidates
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
Top 10 beams from 89 candidates
move one step: pose_idx = tensor([ 3,  0, 10,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 3,  0, 10,  2,  0], device='cuda:0')
  MAGICIAN : ['5.630', '13.430', '9.579', '0.000', '0.000']
  ROS      : x=0.77 m  y=0.46 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.773 m, y=0.462 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.773 m  y=0.462 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.773 m, y=0.462 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.934 0.515 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 14 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0014.pt
historical: 15.0/15
[ImagGauss] step 0014 — 15 pts | opc_moy=0.532 | unseen=0/15 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0014.ply
Beam search remain: 486 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 88 candidates
Beam search step 4/10
Top 10 beams from 85 candidates
Beam search step 5/10
Top 10 beams from 89 candidates
Beam search step 6/10
Top 10 beams from 83 candidates
Beam search step 7/10
Top 10 beams from 89 candidates
Beam search step 8/10
Top 10 beams from 82 candidates
Beam search step 9/10
Top 10 beams from 89 candidates
Beam search step 10/10
Top 10 beams from 81 candidates
move one step: pose_idx = tensor([ 2,  0, 10,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 2,  0, 10,  2,  0], device='cuda:0')
  MAGICIAN : ['2.707', '13.430', '9.579', '0.000', '0.000']
  ROS      : x=0.77 m  y=0.17 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.773 m, y=0.169 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.773 m  y=0.169 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.773 m, y=0.169 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.967 0.319 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 15 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0015.pt
[TSDF snap] 18666 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/tsdf_snapshots/tsdf_step_0015.ply
==========current coverage: 0.012539184952978056
historical: 6.0/6
[ImagGauss] step 0015 — 6 pts | opc_moy=0.529 | unseen=0/6 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0015.ply
Beam search remain: 485 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 88 candidates
Beam search step 4/10
Top 10 beams from 84 candidates
Beam search step 5/10
Top 10 beams from 87 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 89 candidates
Beam search step 8/10
Top 10 beams from 80 candidates
Beam search step 9/10
Top 10 beams from 90 candidates
Beam search step 10/10
Top 10 beams from 80 candidates
move one step: pose_idx = tensor([ 2,  1, 10,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 2,  1, 10,  2,  0], device='cuda:0')
  MAGICIAN : ['2.707', '14.430', '9.579', '0.000', '0.000']
  ROS      : x=0.77 m  y=0.17 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.773 m, y=0.169 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.773 m  y=0.169 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.773 m, y=0.169 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 0.968 0.319 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 16 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0016.pt
historical: 5.0/5
[ImagGauss] step 0016 — 5 pts | opc_moy=0.529 | unseen=0/5 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0016.ply
Beam search remain: 484 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 63 candidates
Beam search step 3/10
Top 10 beams from 87 candidates
Beam search step 4/10
Top 10 beams from 83 candidates
Beam search step 5/10
Top 10 beams from 82 candidates
Beam search step 6/10
Top 10 beams from 81 candidates
Beam search step 7/10
Top 10 beams from 81 candidates
Beam search step 8/10
Top 10 beams from 81 candidates
Beam search step 9/10
Top 10 beams from 81 candidates
Beam search step 10/10
Top 10 beams from 81 candidates
move one step: pose_idx = tensor([ 1,  1, 10,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 1,  1, 10,  2,  0], device='cuda:0')
  MAGICIAN : ['-0.216', '14.430', '9.579', '0.000', '0.000']
  ROS      : x=0.77 m  y=-0.12 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : v
[View] Fermer la fenêtre pour continuer…
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=0.773 m, y=-0.123 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=0.773 m  y=-0.123 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=0.773 m, y=-0.123 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.004 0.034 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 17 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0017.pt
historical: 7.0/7
[ImagGauss] step 0017 — 7 pts | opc_moy=0.509 | unseen=0/7 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0017.ply
Beam search remain: 483 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 62 candidates
Beam search step 3/10
Top 10 beams from 84 candidates
Beam search step 4/10
Top 10 beams from 77 candidates
Beam search step 5/10
Top 10 beams from 81 candidates
Beam search step 6/10
Top 10 beams from 85 candidates
Beam search step 7/10
Top 10 beams from 82 candidates
Beam search step 8/10
Top 10 beams from 86 candidates
Beam search step 9/10
Top 10 beams from 83 candidates
Beam search step 10/10
Top 10 beams from 88 candidates
move one step: pose_idx = tensor([ 1,  1, 11,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 1,  1, 11,  2,  0], device='cuda:0')
  MAGICIAN : ['-0.216', '14.430', '12.634', '0.000', '0.000']
  ROS      : x=1.08 m  y=-0.12 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.078 m, y=-0.123 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=1.078 m  y=-0.123 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.078 m, y=-0.123 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.227 -0.063 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 18 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0018.pt
[TSDF snap] 20976 pts → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/tsdf_snapshots/tsdf_step_0018.ply
historical: 3.0/3
[ImagGauss] step 0018 — 3 pts | opc_moy=0.510 | unseen=0/3 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0018.ply
Beam search remain: 482 steps
Beam search step 1/10
Top 8 beams from 8 candidates
Beam search step 2/10
Top 10 beams from 62 candidates
Beam search step 3/10
Top 10 beams from 79 candidates
Beam search step 4/10
Top 10 beams from 79 candidates
Beam search step 5/10
Top 10 beams from 77 candidates
Beam search step 6/10
Top 10 beams from 80 candidates
Beam search step 7/10
Top 10 beams from 80 candidates
Beam search step 8/10
Top 10 beams from 79 candidates
Beam search step 9/10
Top 10 beams from 76 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([ 0,  1, 11,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 0,  1, 11,  2,  0], device='cuda:0')
  MAGICIAN : ['-3.139', '14.430', '12.634', '0.000', '0.000']
  ROS      : x=1.08 m  y=-0.42 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.078 m, y=-0.415 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=1.078 m  y=-0.415 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.078 m, y=-0.415 m ...
  [ROS] NAVIGATE_RESULT:FAILED:4:
[navigate_to] Logs ROS pendant la navigation :
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
  [ERROR][/mm11] Got an invalid ACK message (header flags indicate that it's ack but the frame has different size than expected
[MagicianBridge] Navigation échouée — goal abandonné.
[Maillon4] Navigation échouée pour la pose tensor([ 0,  1, 11,  2,  0], device='cuda:0') — blacklistée (idx + base (-3.14, 14.43, 0.0)).
historical: 0.0/0
[ImagGauss] step 0018 — 0 pts | opc_moy=0.000 | unseen=0/0 → /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/imagined_gaussians/step_0018.ply
Beam search remain: 482 steps
Beam search step 1/10
Top 7 beams from 7 candidates
Beam search step 2/10
Top 10 beams from 52 candidates
Beam search step 3/10
Top 10 beams from 83 candidates
Beam search step 4/10
Top 10 beams from 77 candidates
Beam search step 5/10
Top 10 beams from 72 candidates
Beam search step 6/10
Top 10 beams from 74 candidates
Beam search step 7/10
Top 10 beams from 74 candidates
Beam search step 8/10
Top 10 beams from 73 candidates
Beam search step 9/10
Top 10 beams from 73 candidates
Beam search step 10/10
Top 10 beams from 73 candidates
move one step: pose_idx = tensor([ 1,  0, 11,  2,  0], device='cuda:0')

============================================================
[MAGICIAN] Prochaine pose : idx=tensor([ 1,  0, 11,  2,  0], device='cuda:0')
  MAGICIAN : ['-0.216', '13.430', '12.634', '0.000', '0.000']
  ROS      : x=1.08 m  y=-0.12 m  θ=0°  tilt=-0°
============================================================
  [ENTRÉE] confirmer  [s] passer  [v] voir nuage  [g X Y θ] goto manuel  [q] quitter : 
[MagicianBridge] Goal converti : TiagoGoal(x=1.078 m, y=-0.123 m, θ=0.0°, head_tilt=-0.0°)
[navigate_to] → x=1.078 m  y=-0.123 m  θ=0.0°  (timeout=120s) …
Executing: bash -c 'source /opt/pal/gallium/setup.bash && python3 /tmp/tiago_navigate_to.py'
  [ROS] Navigation vers x=1.078 m, y=-0.123 m ...
  [ROS] NAVIGATE_RESULT:SUCCESS
[navigate_to] Navigation réussie.
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/stop "{app: head_manager}"'
[head_manager] PAL_STARTUP:STOP:head_manager:ok
Executing: python3 /tmp/tiago_set_head.py
Executing: python3 /tmp/tiago_capture_rgbd_pose_fk.py
[capture_fk] FK: tete stable a -0.0147 rad (commande=-0.0000)
[capture_fk] FK_OK: 1.228 -0.063 1.393
[Scanner] Photo prise — retour tête position neutre.
Executing: python3 /tmp/tiago_set_head.py
Executing: bash -c 'source /opt/pal/gallium/setup.bash && rosservice call /pal_startup_control/start "{app: head_manager, args: ''}"'
[head_manager] PAL_STARTUP:START:head_manager:ok
[Maillon4] Frame 19 sauvegardée : /home/tiago/Bureau/Magician_for_tiago/Results_frames_magician/03/06_16h44/frame_0019.pt

Fermeture connexion SSH…
Disconnected.
Traceback (most recent call last):
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 634, in <module>
    main()
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/run_real.py", line 491, in main
    results = compute_magician_trajectory_tiago(
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/__init__.py", line 48, in compute_magician_trajectory_tiago
    return _impl(*args, **kwargs)
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/magician_planning_tiago.py", line 1187, in compute_magician_trajectory_tiago
    _save_partial_summary()
  File "/home/tiago/Bureau/Magician_for_tiago/tiago_integration/magician_planning_tiago.py", line 479, in _save_partial_summary
    json.dump(data, _f, indent=2)
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/json/__init__.py", line 179, in dump
    for chunk in iterable:
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/json/encoder.py", line 431, in _iterencode
    yield from _iterencode_dict(o, _current_indent_level)
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/json/encoder.py", line 405, in _iterencode_dict
    yield from chunks
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/json/encoder.py", line 325, in _iterencode_list
    yield from chunks
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/json/encoder.py", line 325, in _iterencode_list
    yield from chunks
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/json/encoder.py", line 438, in _iterencode
    o = _default(o)
  File "/home/tiago/miniforge/envs/cloudspace/lib/python3.9/json/encoder.py", line 179, in default
    raise TypeError(f'Object of type {o.__class__.__name__} '
TypeError: Object of type float32 is not JSON serializable
(cloudspace) tiago@tiago-Alienware-m15:~/Bureau/Magician_for_tiago$ 