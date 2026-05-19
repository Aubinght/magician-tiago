Salle V002 à 18h40 mardi 19 mai Faustine et aubin
50 poses magician

Commande :
python tiago_integration/run_real.py \
  --host 10.68.0.1 \
  --n_poses 50 \
  --view

Problmes identifiés : 
- quand il y a NAVIGATION:FAILED, tiago repropose la meme position la fois d'après, il ne devrait pas
- si une pose est innaccessible, elle l'est pour tous les head tilt associé,( pas forcément theta de la base)
- une fois qu'il a proposé une pose, cette pose ne peut en aucun cas etre reproposé exactement
- les paramètres de beam search sont ils bien ?

Observations du résultat final : 
- mesh correcte
- potentiellement plafond incliné ce qui nous semble etrange, mais que de qlq degrés
- uniquement plafond mappé, surement limité a cause des 50 poses de la consignes : 

Visualisation :
- modifier view pour que entre chaque pose, MAGICIAN propose : Entree, s, q ou view. View ouvre alors une fenetre interactive comme pour room_scan_manual.
- a la fin de magician, generer le mesh et le final_hires_v02cm automatiquement.

---

Fixes appliqués (2026-05-19) :
- NAVIGATION:FAILED → blacklist idx (_skipped_poses) + base (X,Y,azim) (_failed_base_keys) dans magician_planning_tiago.py
- Option [v] ajoutée dans le prompt interactif → ouvre Open3D TSDF, reboucle sur le même prompt
- run_real.py génère automatiquement hires_v02cm.ply + mesh (depth=7, quantile=0.15) à la fin
- make_mesh_from_scan.py : --depth et --density-quantile en paramètre (anti-bulles : depth=7, quantile=0.15)
