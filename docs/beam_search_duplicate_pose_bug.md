# Bug beam search — pose dupliquée

**Date :** 2026-05-21  
**Fichier corrigé :** `tiago_integration/magician_planning_tiago.py`

## Symptôme

Le beam search propose deux fois de suite la même pose (ex. `x=2.12 m, y=−1.01 m, θ=90°`), forçant le robot à "naviguer" vers une position où il se trouve déjà.

## Cause racine — deux mécanismes combinés

**Mécanisme 1 : auto-voisinage par clamping de bord de grille**

`get_neighboring_poses()` (`macarons/utility/macarons_utils.py`) génère les voisins en appliquant des décalages ±1 sur chaque dimension, puis clamp les valeurs hors-grille :

```python
res[..., :4][res[..., :4] < 0] = 0
res[..., i][res[..., i] >= max_i] = max_i - 1
```

Quand une dimension de la pose courante est déjà à son minimum (élévation=0 ou hauteur=0), le décalage `−1` produit un voisin identique à la pose courante :

```
pose = [i, j, 0, 0, a]   ← z=0, elev=0
shift z−1  → [i, j, −1, 0, a] → clamp → [i, j, 0, 0, a]  ✗ même pose
shift e−1  → [i, j, 0, −1, a] → clamp → [i, j, 0, 0, a]  ✗ même pose
```

**Mécanisme 2 : fallback visited dans `get_valid_neighbors()`**

```python
if new_valid_neighbors.shape[0] > 0:
    return new_valid_neighbors
else:
    return visited_neighbors   # fallback si tous les voisins sont déjà visités
```

Quand tous les vrais voisins non-visités sont épuisés, la fonction retourne les visités. La pose courante — glissée dans ses propres voisins par clamping — en fait partie et devient candidate.

**Séquence de déclenchement :**

```
Itération N   : beam search → P sélectionné → navigate(P) → update_camera(P)
Itération N+1 : get_neighboring_poses(P) inclut P (clamping)
                get_valid_neighbors() → fallback visited → P candidat
                next_idx = P  ← même pose reproposée
```

## Correctif

Boucle candidate du beam search, avant les autres filtres :

```python
# AVANT
for row in valid_neighbors:
    if _pose_key(row) in _skipped_poses:
        continue

# APRÈS
for row in valid_neighbors:
    if torch.equal(row, beam['current_pose_idx']):
        continue  # boundary clamping can produce self as neighbor
    if _pose_key(row) in _skipped_poses:
        continue
```

## Impact

- **Corrigé :** toute pose à la frontière d'une dimension de grille (fréquent : les poses de bord sont visitées en premier).
- **Non affecté :** poses intérieures — leurs voisins sont toujours distincts de la pose courante.
- **Fallback restant :** si tous les vrais voisins sont visités, le beam search continue d'explorer des poses visitées ≠ pose courante (comportement préexistant, non modifié).
