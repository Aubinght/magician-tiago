# Documentation: Navigation du TIAGO avec `goto` (aller_a.py)

## Vue d'ensemble

Le système `goto` semble être le moyen **le plus précis** de naviguer avec le TIAGO car il utilise la localisation globale du robot dans le repère `map`.

---

## Architecture supposée

### 1. **MoveBase** (robot/ROS)
- Framework de navigation standard en ROS1
- Responsable de la planification de trajectoire et du suivi
- Envoie des commandes de vitesse au robot

### 2. **Système de localisation** (robot/ROS)
Probablement **AMCL** ou **SLAM** — les deux publient constamment:
- **Transformation `map → odom`**: Où est le repère odométrie par rapport au repère global
- Cette transformation permet au robot de connaître sa position absolue dans la carte

### 3. **Cadre de référence global `map`**
- Repère fixe attaché à l'environnement (carte, pièce, etc.)
- Les coordonnées `(x, y, θ)` en repère `map` correspondent à la position réelle du robot
- Confirmé via `tf_list`: `map` → `odom` → `base_footprint` → ...

---

## Pourquoi `goto` est le plus précis

| Méthode | Précision | Repère | Limitations |
|---------|-----------|--------|-------------|
| **goto** (map) | ⭐⭐⭐⭐⭐ Excellente | Global `map` | Nécessite localisation active |
| **goto_odom** | ⭐⭐⭐ Bonne | Local `odom` | Dérive avec le temps |
| **gps** | ⭐⭐ Moyenne | Global GPS | ~5-10m, souvent indisponible |

### Raison:
`goto` navigue dans le repère **`map`** qui est constamment corrigé par le localisateur. Si le robot déraille légèrement, le localisateur corrige l'erreur, et `goto` sera toujours au bon endroit.

---

## Flux de fonctionnement

```
User commande: "goto x=1.5 y=2.3"
                    ↓
            [MoveBase] planifie trajectoire dans map
                    ↓
         [AMCL/SLAM] localise position actuelle dans map
                    ↓
  [Base controller] ajuste vitesses pour suivre le plan
                    ↓
           Robot se déplace dans l'environnement
```

### Localisation continue
1. Capteurs du robot (laser, RGBD) observent l'environnement
2. AMCL/SLAM compare observations avec la carte
3. Corrige la position du robot en continu
4. MoveBase ajuste automatiquement sa trajectoire

---

## Relation avec `capture_rgbd_with_pose`

Les deux utilisent le **même repère global `map`**, mais des frames différentes:

| Commande | Frame | Ce qu'on obtient |
|----------|-------|-----------------|
| **goto x=1.5 y=2.3** | `base_footprint` | Position + orientation de la **base du robot** |
| **snap_rgbd_pose** | `xtion_depth_optical_frame` | Position + orientation de la **caméra** |

### Important:
- `goto` contrôle où se trouve la **base du robot** dans `map`
- `snap_rgbd_pose` donne où se trouve la **caméra** dans `map`
- La caméra est décalée de la base (elle est montée sur la tête du robot)
- Les deux utilisent le même repère global et bénéficient de la même localisation continue ✅

**Exemple concret:**
```
goto x=1.5 y=2.3 theta=0
  → La base du robot est maintenant à (1.5, 2.3) orientée vers l'avant

snap_rgbd_pose
  → La caméra est à (1.48, 2.35, 0.8) avec une orientation légèrement différente
     (décalage dû au offset caméra/base + rotation du cou du robot)
```

---

## Vérification de l'architecture

Pour confirmer cette architecture supposée, exécutez ces commandes **sur le robot**:

### 1. Voir les services de navigation
```bash
rosservice list | grep -E 'move|nav|amcl'
```
**Attendu:** Services comme `/move_base/...`, `/amcl_node/set_pose`, etc.

### 2. Voir les nœuds actifs
```bash
rosnode list | grep -E 'move|nav|amcl|slam'
```
**Attendu:** Nœuds comme `move_base`, `amcl`, ou `slam_gmapping`

### 3. Voir les topics de localisation
```bash
rostopic list | grep -E 'amcl|pose|locali'
```
**Attendu:** Topics comme `/amcl_pose`, `/initialpose`, `/particlecloud`, etc.

### 4. Vérifier l'arborescence TF complète
```bash
rosrun tf tf_monitor map odom 1
```
**Attendu:** Transformation continue `map → odom` avec timestamps

---

## Commandes disponibles

Dans `main.py`, utilisez:

```python
# Navigation de la BASE du robot
Tiago> goto x=1.5 y=2.3
# Navigue la base du robot vers (1.5, 2.3) dans map (orientation par défaut)

Tiago> goto x=1.5 y=2.3 theta=1.57
# Navigue la base du robot vers (1.5, 2.3) avec orientation 1.57 rad

# Capture de la CAMÉRA
Tiago> snap_rgbd_pose
# Capture RGBD + pose de la caméra dans map
# ⚠️ Attention: c'est la pose de la caméra, pas la base!
# La caméra est décalée de la base (montée sur la tête)
```

### Utilisation conseillée:
1. `goto x=1.5 y=2.3` pour déplacer le robot
2. `snap_rgbd_pose` pour capturer ce que la caméra voit à cette position
3. Les deux coordonnées sont dans le même repère `map` mais référencent des parties différentes du robot

---

## Limitations et cas particuliers

### 🔴 Perte de localisation
Si le robot se perd (localisation échoue):
- `goto` ne fonctionnera pas correctement
- **Solution:** Initialiser la pose avec `set_pose` ou redémarrer AMCL

### 🟡 Zones non cartographiées
Si `goto` envoie le robot hors de la zone cartographiée:
- AMCL ne peut pas localiser
- **Solution:** S'assurer que la position cible est dans la carte connue

### 🟢 Odométrie locale
En cas de besoin de navigation locale temporaire:
- Utiliser `goto_odom` pour court terme
- Puis revenir à `goto` pour recouvrer la précision globale

---

## Ressources supplémentaires

- **MoveBase:** [Wiki ROS - move_base](http://wiki.ros.org/move_base)
- **AMCL:** [Wiki ROS - AMCL](http://wiki.ros.org/amcl)
- **TF System:** Voir `tiago_controller/perception/README.md` pour la hiérarchie complète des frames

---

## Résumé: Ce qu'on a appris

| Question | Réponse |
|----------|---------|
| Quel système utilise `goto`? | MoveBase + AMCL/SLAM (supposé) |
| Quel repère utilise `goto`? | Global `map` avec localisation continue |
| Est-ce le plus précis? | ✅ Oui, meilleur que `goto_odom` et `gps` |
| Comment le vérifier? | Voir section "Vérification de l'architecture" |
| Comment l'utiliser avec les captures? | Même repère `map` que `capture_rgbd_with_pose` |

---

**Auteur:** Aubin. Découvert lors du projet de capture RGBD + pose (6 mai 2026)  
**Dernière mise à jour:** 8 mai 2026
