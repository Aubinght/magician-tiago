# 📋 INVENTAIRE MODULES ROS/TIAGo

| Fonction | Fichier | Chaîne TF | Module ROS | Donnée | Explication |
|----------|---------|-----------|------------|--------|-------------|
| TiagoClient.connect | ./tiago_controller/client.py | NON TROUVE | NON TROUVE (SSH/SFTP via paramiko) | Connexion distante | Etablit la connexion SSH/SFTP pour permettre l'execution distante de scripts ROS. |
| TiagoClient.execute_command | ./tiago_controller/client.py | NON TROUVE | source /opt/ros/* (ROS1/ROS2) | Sortie commande distante | Source l'environnement ROS sur le robot puis execute la commande distante demandee. |
| TiagoClient.disconnect | ./tiago_controller/client.py | NON TROUVE | NON TROUVE (SSH/SFTP) | Fermeture session | Ferme proprement SSH et SFTP sur le robot afin d'eviter des sockets orphelines. |
| MovementController.forward | ./tiago_controller/exploration/movement.py | NON TROUVE | rospy; geometry_msgs/Twist; topic /mobile_base_controller/cmd_vel | Vitesse lineaire | Publie une commande avant sur cmd_vel pour faire avancer la base mobile. |
| MovementController.backward | ./tiago_controller/exploration/movement.py | NON TROUVE | rospy; geometry_msgs/Twist; topic /mobile_base_controller/cmd_vel | Vitesse lineaire | Publie une commande arriere sur cmd_vel pour reculer la base en securite. |
| MovementController.turn | ./tiago_controller/exploration/movement.py | NON TROUVE | rospy; geometry_msgs/Twist; topic /mobile_base_controller/cmd_vel | Vitesse angulaire | Publie une commande angulaire sur cmd_vel pour tourner la base sur place. |
| MovementController.set_pose | ./tiago_controller/exploration/movement.py | map (frame_id explicite) | rospy; geometry_msgs/PoseWithCovarianceStamped; topic /initialpose | Pose 2D (map) | Publie un PoseWithCovarianceStamped sur /initialpose pour recaler AMCL dans map rapidement. |
| CameraInterface.capture_image | ./tiago_controller/perception/camera.py | NON TROUVE | rospy; sensor_msgs/Image; cv_bridge; topic /xtion/rgb/image_raw | Image RGB | Attend une image RGB puis la sauvegarde et la telecharge sur le PC. |
| CameraInterface.capture_rgbd | ./tiago_controller/perception/camera.py | NON TROUVE | rospy; sensor_msgs/Image; cv_bridge; topics /xtion/rgb/image_raw, /xtion/depth_registered/image_raw | RGB + profondeur | Capture RGB et depth, convertit le depth en PNG, puis telecharge les fichiers. |
| capture_rgbd_with_pose | ./tiago_controller/perception/capture_pose.py | map → odom → base_footprint → base_link → head_1_link → head_2_link → xtion_link → xtion_depth_frame → xtion_depth_optical_frame | rospy; tf2_ros; sensor_msgs/Image; cv_bridge; topics /xtion/rgb/image_raw, /xtion/depth_registered/image_raw | Pose 3D + RGBD | Capture RGBD puis lit la transformation TF `map`→`xtion_depth_optical_frame` pour retourner la pose de la caméra dans la carte globale. |
| ExplorationManager.run_routine | ./tiago_controller/exploration/exploration.py | NON TROUVE | NON TROUVE (appelle MovementController/CameraInterface) | Sequence exploration | Enchaine plusieurs etapes d'exploration en combinant capture d'image, traitement et rotation. |
| gps (remote_code inline) | ./main.py | frame_id de /direct_laser_odometry/odom (NON TROUVE) | rospy; sensor_msgs/NavSatFix; nav_msgs/Odometry; topics /gps/fix, /direct_laser_odometry/odom | Coordonnees GPS ou odom | Lit /gps/fix si disponible, sinon lit l'odometrie laser pour localiser grossierement. |
| tf_list (remote_code inline) | ./main.py | NON TROUVE (liste toutes frames) | rospy; tf2_ros | Liste frames TF | Interroge tf2_ros pour lister toutes les frames publiees et diagnostiquer TF. |
| rosenv (remote_code inline) | ./main.py | NON TROUVE | rclpy (test import) | Infos environnement | Affiche variables ROS et chemins Python pour verifier l'environnement du robot. |
| recuperer_laser (script main) | ./telecommande/recuperer_laser.py | frame_id LaserScan (NON TROUVE) | rospy; sensor_msgs/LaserScan; topics /scan_raw, /scan_rear_raw | Distances obstacles | Lit LaserScan avant et arriere puis calcule distances minimales et frontales. |
| goto (script main) | ./telecommande/aller_a.py | map (frame_id explicite) | rospy; actionlib; move_base_msgs/MoveBaseAction; tf.transformations | Goal 2D (map) | Envoie un objectif MoveBase en frame map pour atteindre X, Y, theta. |
| goto_odom (script main) | ./telecommande/aller_a_odom.py | odom (ou frame_id de /direct_laser_odometry/odom) | rospy; actionlib; move_base_msgs/MoveBaseAction; nav_msgs/Odometry; tf.transformations; topic /direct_laser_odometry/odom | Goal 2D (odom) | Utilise le frame odom courant puis envoie un objectif MoveBase en odom. |

## 🔍 REMARQUES ARCHITECTURE
- La capture_pose (RGBD + TF) interroge `tf2_ros` pour obtenir la pose caméra dans `map` (chaîne complète confirmée dans `tiago_controller/perception/README.md`), alors que la navigation utilise `move_base`/`cmd_vel` sans lookup TF explicite côté contrôleur local.
- Les sources de localisation sont multiples: /gps/fix prioritaire, sinon /direct_laser_odometry/odom; la navigation accepte des goals en map ou en odom.
- Dependances TF critiques: map->(camera) pour capture_pose, et map/odom->base_link attendues par move_base, mais les intermediaires ne sont pas visibles dans ce code.
- Frame caméra confirmée: la `perception/README.md` indique que le robot publie `xtion_depth_optical_frame` (chaine TF complète listée), donc `main.py` utilisant `xtion_depth_optical_frame` est cohérent avec le robot Noetic.
- README.md ne reference pas xtion_depth_optical_frame; la seule mention est dans main.py, ce qui peut rendre la configuration moins claire.
- telecommande/recuperer_gps.py existe mais n'est pas appele par main.py, qui embarque son propre code GPS inline.
\
**Distribution ROS confirmée**: Le robot utilise ROS1 Noetic (voir `tiago_controller/perception/README.md`), donc les scripts distants basés sur `rospy`, `tf2_ros`, `move_base`, et `sensor_msgs` sont compatibles et attendus.

## **Légende**

- **NON TROUVÉ** : indique qu'aucune référence explicite à la donnée (frame TF, topic, ou import) n'a été trouvée dans le code du dépôt. Cela signifie que la dépendance peut exister sur le robot mais n'est pas visible ou vérifiable depuis les scripts présents ici.
- **Chaîne TF (map→...→target_frame)** : représente la chaîne attendue de frames de référence entre `map` (ou autre frame globale) et la frame ciblée (ex. `xtion_depth_optical_frame`). Les maillons intermédiaires ne sont listés que s'ils apparaissent explicitement dans le code ; sinon ils sont notés `...` et doivent être vérifiés sur le robot via l'outil TF.
- **Module ROS** : bibliothèques/imports utilisés dans les scripts distants (par exemple `rospy`, `tf2_ros`, `sensor_msgs`). Si le script ne montre pas l'import explicite, la cellule peut contenir `NON TROUVÉ`.
- **Donnée** : type retourné ou publié (ex. `Pose 3D caméra`, `Image RGB`, `LaserScan`, `Coordonnées GPS`). Ceci est déduit du message ROS manipulé dans le script.
- **Explication** : décrit le QUOI (ce que fait le module) et le POURQUOI (raison d'usage). Les explications sont intentionnellement complètes (>10 mots) et basées uniquement sur le code présent.

## **Conseils de vérification sur le robot**

- Pour lister les frames TF disponibles sur le robot, exécuter la commande `tf_list` depuis `main.py` ou lancer le script distant généré (`/tmp/tf_list.py`) ; cela affichera l'arbre TF effectif.
- Si une ligne indique `NON TROUVÉ` pour une frame (ex. `xtion_depth_optical_frame`), vérifier la présence du capteur et le nom exact de la frame avec `rosrun tf tf_monitor` (ROS1) ou `ros2 run tf2_tools view_frames` (ROS2) selon l'installation.
- Lors d'un doute entre `camera_depth_optical_frame` et `xtion_depth_optical_frame`, privilégier la lecture directe de `tf_buffer.all_frames_as_string()` sur le robot pour éviter toute hypothèse.
- Les scripts du dépôt sont majoritairement écrits pour ROS1 (`rospy`, `move_base`, `tf2_ros` avec rospy). Assurez-vous que le robot exécute une distribution ROS1 compatible (noetic/melodic/kinetic) pour que les actions et topics fonctionnent.

## **Notes**

- Tous les chemins de fichiers dans le tableau sont relatifs à la racine du dépôt.
- « NON TROUVÉ » n'implique pas forcément une erreur à l'exécution : cela signifie seulement que la référence n'a pas été trouvée dans le code ici et doit être validée sur la plateforme robot.

