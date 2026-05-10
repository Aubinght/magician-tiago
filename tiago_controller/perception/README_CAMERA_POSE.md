# Resume - Pipeline RGBD + Pose (TIAGO)

Legende:
- `*` = ajoute par notre code dans ce projet.
- `(notre code)` = fonction, commande ou logique implementee dans le repo.
- `(robot/ROS)` = information, frame ou comportement deja fourni par le robot et son stack ROS.

## Conclusions sur le robot
- Le robot tourne sous ROS1 Noetic (robot/ROS).
- La frame map existe et odom est enfant de map (robot/ROS).
- La camera depth utilise xtion_depth_optical_frame et non camera_depth_optical_frame (robot/ROS).
- La pose retournee est une transformation TF, pas du GPS (robot/ROS).

## Methode de pose
- La pose est obtenue par TF via lookup_transform(parent, child, ...) (robot/ROS).
- translation = position 3D de child exprimee dans parent (robot/ROS).
- quaternion = orientation 3D correspondante (robot/ROS).
- La pose peut combiner localisation (map), odometrie (odom) et l'arbre TF (robot/ROS).

Idee pratique: imaginez que `parent` est le repere de reference et que `child` est l'objet qu'on veut localiser.
- `translation` dit ou se trouve `child` par rapport a `parent`.
- `quaternion` dit dans quelle orientation est tourne `child` par rapport a `parent`.

Dans notre cas, `parent = map` et `child = xtion_depth_optical_frame`.
- `map` est la carte globale du robot: un repere fixe qui sert de reference dans l'environnement.
- `xtion_depth_optical_frame` est le repere optique de la camera depth: oui, ici `child` correspond bien a la camera depth.

Concretement, le resultat TF signifie donc: "ou se trouve la camera depth dans la carte, et comment elle est orientee dans cette carte".

## Fonctions et commandes implementees
* capture_rgbd_with_pose(...) (notre code)
  - Lance un script ROS1 distant via SSH (notre code).
  - Capture RGB + Depth (robot/ROS).
  - Recupere la pose TF (robot/ROS).
* snap_rgbd_pose (commande interactive) (notre code)
  - Capture RGBD + pose (notre code + robot/ROS).
* rosenv (commande interactive) (notre code)
  - Diagnostique l'environnement ROS distant (robot/ROS + notre code).
* tf_list (commande interactive) (notre code)
  - Liste les frames TF disponibles (robot/ROS + notre code).

## Infos reutilisables de tf_list
Le robot publie une chaine TF complete depuis map jusqu'a la camera (robot/ROS):

map -> odom -> base_footprint -> base_link -> head_1_link -> head_2_link -> xtion_link -> xtion_depth_frame -> xtion_depth_optical_frame

Frames utiles identifiees:
- map (repere global, robot/ROS)
- odom (odometrie, enfant de map, robot/ROS)
- base_footprint, base_link (base mobile, robot/ROS)
- head_1_link, head_2_link (tete, robot/ROS)
- xtion_link, xtion_rgb_frame, xtion_depth_frame (robot/ROS)
- xtion_depth_optical_frame, xtion_rgb_optical_frame (robot/ROS)

Conclusion: pour la pose camera, utiliser parent=map et child=xtion_depth_optical_frame (robot/ROS).

Liste brute tf_list (frames publiees):
- Frame base_antenna_left_link exists with parent base_link. (robot/ROS)
- Frame base_link exists with parent base_footprint. (robot/ROS)
- Frame base_antenna_right_link exists with parent base_link. (robot/ROS)
- Frame base_dock_link exists with parent base_link. (robot/ROS)
- Frame base_footprint exists with parent odom. (robot/ROS)
- Frame base_front_laser_link exists with parent base_link. (robot/ROS)
- Frame base_imu_link exists with parent base_link. (robot/ROS)
- Frame base_rear_laser_link exists with parent base_link. (robot/ROS)
- Frame rgbd_laser_link exists with parent base_footprint. (robot/ROS)
- Frame suspension_front_left_link exists with parent base_link. (robot/ROS)
- Frame suspension_front_right_link exists with parent base_link. (robot/ROS)
- Frame suspension_rear_left_link exists with parent base_link. (robot/ROS)
- Frame suspension_rear_right_link exists with parent base_link. (robot/ROS)
- Frame torso_fixed_column_link exists with parent base_link. (robot/ROS)
- Frame torso_fixed_link exists with parent base_link. (robot/ROS)
- Frame virtual_base_laser_link exists with parent base_link. (robot/ROS)
- Frame xtion_depth_frame exists with parent xtion_rgb_frame. (robot/ROS)
- Frame xtion_rgb_frame exists with parent xtion_orbbec_aux_joint_frame. (robot/ROS)
- Frame xtion_depth_optical_frame exists with parent xtion_depth_frame. (robot/ROS)
- Frame xtion_link exists with parent head_2_link. (robot/ROS)
- Frame head_2_link exists with parent head_1_link. (robot/ROS)
- Frame xtion_optical_frame exists with parent xtion_link. (robot/ROS)
- Frame xtion_orbbec_aux_joint_frame exists with parent xtion_link. (robot/ROS)
- Frame xtion_rgb_optical_frame exists with parent xtion_rgb_frame. (robot/ROS)
- Frame odom exists with parent map. (robot/ROS)
- Frame head_1_link exists with parent torso_lift_link. (robot/ROS)
- Frame torso_lift_link exists with parent torso_fixed_link. (robot/ROS)
- Frame wheel_front_left_link exists with parent suspension_front_left_link. (robot/ROS)
- Frame wheel_front_right_link exists with parent suspension_front_right_link. (robot/ROS)
- Frame wheel_rear_left_link exists with parent suspension_rear_left_link. (robot/ROS)
- Frame wheel_rear_right_link exists with parent suspension_rear_right_link. (robot/ROS)

## Erreurs identifiees et corrigees
- rclpy absent -> passage a rospy (robot/ROS + notre code).
- Poses nulles -> mauvais frame child corrige (notre code).
- Commands shell tapees dans le prompt -> commandes dediees ajoutees (notre code).

## Pipeline final
1. tf_list pour decouvrir les frames (notre code + robot/ROS).
2. snap_rgbd_pose pour capturer RGBD + pose (notre code + robot/ROS).
3. Utiliser map -> xtion_depth_optical_frame pour la pose (robot/ROS).