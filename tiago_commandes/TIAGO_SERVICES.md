# S'affranchir des services autonomes de TIAGo

TIAGo embarque plusieurs services PAL qui tournent en fond et interfèrent avec le contrôle custom :
la tête qui remonte toute seule, la détection d'obstacles qui annule des goals, le face tracking qui
détourne la tête... Ce document liste comment les inspecter et les neutraliser.

Pour inspecter le robot de façon interactive, utilise le shell dédié :

```bash
python tiago_commandes/tiago_ros_shell.py
```

---

## Consulter TOUT ce qui tourne

### Tous les services actifs
```
ros> services
```
Équivalent : `rosservice list`

### Tous les topics publiés/souscrits
```
ros> topics
```
Équivalent : `rostopic list`

### Tous les nœuds actifs
```
ros> nodes
```
Équivalent : `rosnode list`

### Tous les paramètres ROS
```
ros> params
```
Équivalent : `rosparam list`

---

## Filtrer par domaine (raccourcis)

### Head / Gaze manager — responsable du mouvement autonome de tête
```
ros> gaze
```
Cherche dans services + topics + nodes : `gaze`, `head`, `neck`

### Sécurité (pal_base_safety, collision, obstacles)
```
ros> safety
```
Cherche : `safety`, `collision`, `obstacle`, `emergency`

### Face tracking (MediaPipe, person following)
```
ros> face
```
Cherche : `face`, `person`, `mediapipe`, `tracking`

### Navigation (move_base, costmaps)
```
ros> move
```
Cherche : `move_base`, `navigation`, `planner`, `costmap`

### Tout ce qui est PAL
```
ros> pal
```
Cherche : `pal_`

---

## Inspecter un élément précis

```
ros> info node /head_manager
ros> info service /disable_gaze
ros> info topic /xtion/rgb/image_raw
ros> type /move_base/make_plan
```

---

## Agir sur un service

### Appeler un service sans argument
```
ros> call /disable_gaze {}
ros> call /disable_neck {}
ros> call /enable_neck {}
```

### Appeler avec argument
```
ros> call /pal_startup_control/stop "{name: 'head_manager'}"
ros> call /pal_startup_control/start "{name: 'head_manager'}"
```

### Lire/modifier un paramètre
```
ros> get /move_base/local_costmap/obstacle_layer/enabled
ros> set /move_base/local_costmap/obstacle_layer/enabled false
```

---

## Écouter un topic (une seule frame)

```
ros> echo /joint_states
ros> echo /amcl_pose
```

### Mesurer la fréquence d'un topic (4 s)
```
ros> hz /xtion/rgb/image_raw
ros> hz /scan_raw
```

---

## Commande shell directe sur le robot

```
ros> sh rosnode kill /head_manager
ros> sh cat /opt/pal/ferrum/share/tiago_bringup/launch/tiago_bringup.launch
ros> sh ls /opt/pal/
```

---

## Arrêt d'urgence pendant une navigation (room_scan_manual bloqué)

`room_scan_manual.py` est bloquant pendant `go`/`gos` — le prompt `Scan>` ne revient
qu'à la fin de la navigation. Pour stopper le robot pendant ce temps :

### Option recommandée — ros shell dans un second terminal

```bash
# Terminal 2 (pendant que room_scan_manual tourne en terminal 1)
python tiago_commandes/tiago_ros_shell.py
```

**Annuler le goal MoveBase (arrêt propre) :**
```
ros> sh rostopic pub -1 /move_base/cancel actionlib_msgs/GoalID '{}'
```

**Vitesse zéro immédiate (arrêt brutal) :**
```
ros> sh rostopic pub -1 /mobile_base_controller/cmd_vel geometry_msgs/Twist '{}'
```

**Pause navigation PAL (si disponible) :**
```
ros> sh rostopic pub -1 /pause_navigation std_msgs/Bool "data: true"
```

### En dernier recours

`Ctrl+C` dans room_scan_manual — tue le processus Mac. Le script SSH sur le robot
est orphelin ; MoveBase continue quelques secondes puis abandonne le goal (timeout).

### Vérification santé navigation après incident

```
ros> sh rosnode list | grep -E 'mm11|move_base|head_manager'
```
→ Les trois doivent être présents. Si `/mm11` manque : restart physique du robot.

**À NE PAS FAIRE :** `rosnode kill /mm11` ou `rosnode kill /pal_head_manager` —
PAL ne redémarre pas les nœuds tués, ce qui casse la navigation jusqu'au restart.

---

## Services observés sur TIAGo — session 2026-05-19

Résultat de la commande `services` dans `room_scan_manual.py` (filtre `gaze|head|neck|startup|safety`) :

### Services ROS actifs (liés tête / startup)
```
/head_controller/incrementer/get_loggers
/head_controller/incrementer/set_logger_level
/head_controller/point_head_action/get_loggers
/head_controller/point_head_action/set_logger_level
/head_controller/query_state
/pal_head_manager/get_loggers
/pal_head_manager/set_logger_level
/pal_startup_control/get_log
/pal_startup_control/get_log_file
/pal_startup_control/get_loggers
/pal_startup_control/set_logger_level
/pal_startup_control/start
/pal_startup_control/stop
/pal_startup_startup_extras/get_log
/pal_startup_startup_extras/get_log_file
/pal_startup_startup_extras/get_loggers
/pal_startup_startup_extras/set_logger_level
/pal_startup_startup_extras/start
/pal_startup_startup_extras/stop
```

### Nœuds actifs (liés tête / gaze / manager)
```
/head_controller/incrementer
/head_controller/point_head_action
/motion_manager_from_tts_feedback_node
/pal_head_manager                          ← RESPONSABLE du retour autonome de tête
/pal_led_manager
/pal_map_manager_tiago_228c_8440_5531027984449841455
/pal_motion_manager_node
/pose_manager
/touch_display_manager
/xtion/xtion_nodelet_manager
```

### Conclusion : head manager identifié

Le nœud `/pal_head_manager` est le responsable du mouvement autonome de tête.
Il est contrôlé via `/pal_startup_control` :

```bash
# Désactiver avant set_head_tilt + capture
rosservice call /pal_startup_control/stop "{name: 'head_manager'}"

# Réactiver après capture
rosservice call /pal_startup_control/start "{name: 'head_manager'}"
```

Note : `/pal_startup_control/get_state` était indisponible lors de cette session
(retourne "service indisponible") — ne pas compter dessus pour vérifier l'état.

---

## Investigation prévue — prochaine session robot

### Objectif : confirmer disable head_manager

Implémenté dans `magician_bridge.py` (`disable_head_manager` / `enable_head_manager`).
À vérifier en conditions réelles : après `set_head_tilt`, la tête doit rester fixe.

```
ros> hz /head_controller/command
```
→ mesurer si des commandes tête arrivent toujours depuis head_manager désactivé.

### Objectif : identifier le responsable du mouvement autonome de tête ✓ RÉSOLU

Les frames 08, 09, 17 de la session 13_05_20h40 avaient un tz aberrant (–1.5 à –9 cm vs nominal 1.243 m).
Cause confirmée : `/pal_head_manager` reprend le contrôle après `set_head_tilt`.
Solution implémentée : disable avant set_head_tilt, enable après capture.

### Objectif : comprendre les impacts de `gos` vs `go`

`gos` désactive `pal_base_safety` pendant la navigation et capture même sur `STOPPED_BY_OBSTACLE`.
Le champ `command` est maintenant loggé dans `scan_log.json` — corréler avec les merges foireux.

```
ros> safety
```
→ voir tous les services de sécurité disponibles et leurs noms exacts

```
ros> info service /pal_base_safety/disable
```
→ confirmer l'interface

### Objectif : identifier le face tracking

```
ros> face
```
→ est-ce que MediaPipe ou un équivalent tourne ? Est-ce qu'il envoie des goals au head_controller ?

```
ros> hz /head_controller/command
```
→ mesurer si des commandes tête arrivent même quand on ne fait rien
