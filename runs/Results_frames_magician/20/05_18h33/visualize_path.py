import json
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

import os
DATA_DIR = os.path.dirname(os.path.abspath(__file__))

with open(f'{DATA_DIR}/scan_log.json') as f:
    scan_log = json.load(f)

def quat_to_yaw(qx, qy, qz, qw):
    return math.degrees(math.atan2(2*(qw*qz + qx*qy), 1 - 2*(qy**2 + qz**2)))

xs, ys, thetas, tilts = [], [], [], []
for entry in scan_log:
    t = entry['translation']
    q = entry['quaternion']
    theta = quat_to_yaw(*q) + 90  # camera yaw + 90° = robot heading
    xs.append(t[0])
    ys.append(t[1])
    thetas.append(theta)
    tilts.append(entry['head_joints']['head_2'])

xs = np.array(xs)
ys = np.array(ys)
thetas = np.array(thetas)
tilts = np.array(tilts)

X_mags = ys * 10
Z_mags = xs * 10

# Grilles MAGICIAN (valeurs réelles extraites des logs)
X_grid = np.array([-30.05, -19.15, -8.25, 2.65, 13.55])
Z_grid = np.array([-40.85, -31.55, -22.25, -12.95, -3.65, 5.65, 14.95, 24.25, 33.55, 42.85])

n = len(xs)
cmap = plt.cm.plasma
norm = Normalize(vmin=0, vmax=n - 1)
colors = cmap(norm(np.arange(n)))

tilt_up   = tilts >  0.1   # head2 > 0 → tête monte → elev_deg<0 (MAGICIAN regarde bas)
tilt_down = tilts < -0.1   # head2 < 0 → tête descend → elev_deg>0 (MAGICIAN regarde haut)
tilt_flat = ~tilt_up & ~tilt_down

fig, axes = plt.subplots(1, 3, figsize=(22, 7),
                         gridspec_kw={'width_ratios': [2, 2.5, 1.4]})
fig.suptitle('TIAGo — MAGICIAN run (86 captures, 7 skips)',
             fontsize=13, fontweight='bold')

sm = ScalarMappable(cmap=cmap, norm=norm)
sm.set_array([])

# ─── SUBPLOT 1 : repère ROS ───────────────────────────────────────────────────
ax = axes[0]
ax.set_title('Trajectoire — repère ROS (map)', fontsize=11)

# Contours pièce et zone navigable caméra
ax.add_patch(plt.Rectangle((-5.05, -4.05), 10.3, 6.45,
    fill=False, edgecolor='#888', lw=1.5, ls='--', label='Scène totale'))
ax.add_patch(plt.Rectangle((-4.55, -3.55), 9.3, 5.45,
    fill=False, edgecolor='steelblue', lw=1, ls=':', label='Zone navigable caméra'))

# Tracé du chemin
for i in range(n - 1):
    ax.plot([xs[i], xs[i+1]], [ys[i], ys[i+1]], color=cmap(norm(i)), alpha=0.5, lw=1.2)

# Points selon tilt
ax.scatter(xs[tilt_flat], ys[tilt_flat], c=colors[tilt_flat], s=28, marker='o', zorder=3)
ax.scatter(xs[tilt_up],   ys[tilt_up],   c=colors[tilt_up],   s=55, marker='^', zorder=4, label='tilt +30° (bas→haut)')
ax.scatter(xs[tilt_down], ys[tilt_down], c=colors[tilt_down], s=55, marker='v', zorder=4, label='tilt -30° (haut→bas)')

# Flèches de direction (1 sur 4)
for i in range(0, n, 4):
    th = math.radians(thetas[i])
    ax.annotate('', xy=(xs[i] + 0.18*math.cos(th), ys[i] + 0.18*math.sin(th)),
                xytext=(xs[i], ys[i]),
                arrowprops=dict(arrowstyle='->', color='k', lw=0.7))

ax.scatter([xs[0]],  [ys[0]],  c='lime',  s=120, marker='*', zorder=6, label='Départ')
ax.scatter([xs[-1]], [ys[-1]], c='red',   s=120, marker='X', zorder=6, label='Fin')

ax.set_xlabel('x_ros = Z_mag/10  [m]')
ax.set_ylabel('y_ros = X_mag/10  [m]')
ax.set_xlim(-5.3, 5.5); ax.set_ylim(-4.3, 2.7)
ax.set_aspect('equal')
ax.grid(True, alpha=0.25)
ax.legend(fontsize=7, loc='upper right')
plt.colorbar(sm, ax=ax, label='Index capture (scan_log)', shrink=0.72)

# ─── SUBPLOT 2 : repère MAGICIAN ─────────────────────────────────────────────
ax = axes[1]
ax.set_title('Trajectoire — repère MAGICIAN\n(X_mag = y_ros×10, Z_mag = x_ros×10)', fontsize=11)

ax.add_patch(plt.Rectangle((-50.5, -40.5), 103, 64.5,
    fill=False, edgecolor='#888', lw=1.5, ls='--'))
ax.add_patch(plt.Rectangle((-45.5, -35.5), 93, 54.5,
    fill=False, edgecolor='steelblue', lw=1, ls=':'))

# Lignes de grille MAGICIAN
for xg in X_grid:
    ax.axhline(xg, color='gray', alpha=0.2, lw=0.6)
for zg in Z_grid:
    ax.axvline(zg, color='gray', alpha=0.2, lw=0.6)
# Labels de grille
for i, xg in enumerate(X_grid):
    ax.text(-52, xg, f'X{i}', fontsize=6, va='center', color='gray')
for i, zg in enumerate(Z_grid):
    ax.text(zg, -42.5, f'Z{i}', fontsize=6, ha='center', color='gray')

for i in range(n - 1):
    ax.plot([Z_mags[i], Z_mags[i+1]], [X_mags[i], X_mags[i+1]], color=cmap(norm(i)), alpha=0.5, lw=1.2)

ax.scatter(Z_mags[tilt_flat], X_mags[tilt_flat], c=colors[tilt_flat], s=28, marker='o', zorder=3)
ax.scatter(Z_mags[tilt_up],   X_mags[tilt_up],   c=colors[tilt_up],   s=55, marker='^', zorder=4)
ax.scatter(Z_mags[tilt_down], X_mags[tilt_down], c=colors[tilt_down], s=55, marker='v', zorder=4)

for i in range(0, n, 4):
    th = math.radians(thetas[i])
    dZ = math.cos(th) * 1.8
    dX = math.sin(th) * 1.8
    ax.annotate('', xy=(Z_mags[i]+dZ, X_mags[i]+dX), xytext=(Z_mags[i], X_mags[i]),
                arrowprops=dict(arrowstyle='->', color='k', lw=0.7))

ax.scatter([Z_mags[0]],  [X_mags[0]],  c='lime', s=120, marker='*', zorder=6)
ax.scatter([Z_mags[-1]], [X_mags[-1]], c='red',  s=120, marker='X', zorder=6)

ax.set_xlabel('Z_mag (profondeur)  [u. MAGICIAN = 10 cm]')
ax.set_ylabel('X_mag (latéral)  [u. MAGICIAN]')
ax.set_xlim(-55, 55); ax.set_ylim(-44, 26)
ax.set_aspect('equal')
plt.colorbar(sm, ax=ax, label='Index capture (scan_log)', shrink=0.72)

# ─── SUBPLOT 3 : heatmap grille ──────────────────────────────────────────────
ax = axes[2]
ax.set_title('Heatmap — cellules MAGICIAN visitées\n(X_idx × Z_idx, toutes captures confondues)', fontsize=11)

grid = np.zeros((5, 10))
for i in range(n):
    xi = int(np.argmin(np.abs(X_grid - X_mags[i])))
    zi = int(np.argmin(np.abs(Z_grid - Z_mags[i])))
    grid[xi, zi] += 1

im = ax.imshow(grid, cmap='YlOrRd', origin='lower', aspect='auto', extent=[-0.5, 9.5, -0.5, 4.5])
plt.colorbar(im, ax=ax, label='Nb de captures')

ax.set_xticks(range(10))
ax.set_xticklabels([f'Z{i}\n{Z_grid[i]:.0f}\n({Z_grid[i]/10:.1f}m)' for i in range(10)], fontsize=6.5)
ax.set_yticks(range(5))
ax.set_yticklabels([f'X{i}  ({X_grid[i]:.0f} = {X_grid[i]/10:.2f}m)' for i in range(5)], fontsize=8)
ax.set_xlabel('Z_idx  (profondeur, x_ros)')
ax.set_ylabel('X_idx  (latéral, y_ros)')

for xi in range(5):
    for zi in range(10):
        v = int(grid[xi, zi])
        if v > 0:
            ax.text(zi, xi, str(v), ha='center', va='center', fontsize=10, fontweight='bold',
                    color='white' if v > grid.max() * 0.55 else 'black')

plt.tight_layout(rect=[0, 0, 1, 0.96])
out = f'{DATA_DIR}/path_visualization.png'
plt.savefig(out, dpi=150, bbox_inches='tight')
print(f'Sauvegardé : {out}')
plt.show()
