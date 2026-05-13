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

## Investigation prévue — prochaine session robot

### Objectif : identifier le responsable du mouvement autonome de tête

Les frames 08, 09, 17 de la session 13_05_20h40 ont un tz aberrant (–1.5 à –9 cm vs nominal 1.243 m).
La tête remonte après un `set_head_tilt` — un nœud PAL reprend le contrôle.

**Séquence à exécuter** :

```
ros> gaze
```
→ noter tous les services contenant `gaze`, `head`, `neck`

```
ros> nodes head
```
→ identifier le nœud propriétaire

```
ros> info node /NOM_DU_NOEUD
```
→ voir ses topics et services

```
ros> call /disable_gaze {}
```
→ tester si la tête reste fixe ensuite (faire `set_head_tilt` depuis room_scan_manual, observer)

```
ros> call /enable_neck {}
```
→ réactiver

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
