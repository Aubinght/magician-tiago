# Room Scan Manual (TIAGo)

Ce dossier contient le script `room_scan_manual.py` pour reconstruire une piece en 3D avec TIAGo, en mode manuel (capture et navigation commandees par l'utilisateur).

## 1) Installation rapide (environnement propre)

Depuis la racine du projet (`MAGICIAN_last`), lancez:

```bash
source ~/miniforge3/etc/profile.d/conda.sh
bash scripts/setup_room_scan_env.sh
conda activate magician-roomscan
```

Le script `scripts/setup_room_scan_env.sh`:
- cree un nouvel environnement conda propre,
- installe des versions de paquets compatibles,
- verifie les imports critiques (`numpy`, `open3d`, `torch`, etc.).

Par defaut, le nom de l'environnement est `magician-roomscan`.

Pour choisir un autre nom:

```bash
bash scripts/setup_room_scan_env.sh mon-env-tiago
conda activate mon-env-tiago
```

## 2) Lancer le script

Toujours depuis la racine du projet:

```bash
python tiago_integration/room_scan_manual.py --help
python tiago_integration/room_scan_manual.py
```

Avec options utiles:

```bash
python tiago_integration/room_scan_manual.py \
  --host 10.68.0.1 \
  --user pal \
  --room-x 6.0 \
  --room-z 4.0 \
  --room-y 3.0 \
  --voxel 0.04 \
  --save-dir output_scan
```

## 3) Utilisation de la REPL (dans le script)

Une fois le script lance, vous pouvez utiliser:
- `capture` : capture RGB-D a la position courante,
- `go <x> <y> [theta_deg]` : navigation puis capture automatique,
- `status` : resume du dernier merge,
- `view` : visualisation Open3D,
- `save [fichier.ply]` : sauvegarde du nuage final,
- `quit` / `exit` : sortie propre.

## 4) Sorties generees

Par defaut dans `output_scan/`:
- `scan_0001.ply`, `scan_0002.ply`, ...
- `scan_final.ply`
- `scan_log.json`

## 5) Depannage rapide

### Erreur: mauvais conda actif

Verifiez:

```bash
echo "$CONDA_PREFIX"
which python
python -c "import sys; print(sys.executable)"
```

Les chemins doivent pointer vers l'environnement cree (`.../envs/magician-roomscan` ou votre nom custom).

### Erreur de module manquant

Relancez simplement l'installation:

```bash
bash scripts/setup_room_scan_env.sh
conda activate magician-roomscan
```

## 6) Notes

- Le script suppose un acces SSH au robot TIAGo et un stack ROS fonctionnel cote robot.
- Le fichier `tiago_commandes/password.txt` peut etre utilise pour eviter une saisie de mot de passe interactive.
