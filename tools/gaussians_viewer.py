#!/usr/bin/env python3
"""
Viewer step-par-step des imagined gaussians MAGICIAN.

Affiche pour chaque step :
  - Imagined gaussians du step courant (PLY step_XXXX.ply)
  - Nuage de points accumulé (frames scan_log.json 0..step) en fond gris
  - Trajectoire caméra bleu→rouge (sphères + lineset)
  - Label step / n gaussians haut-droite

Touches :
  [ESPACE] / [→]  step suivant
  [←]             step précédent
  [-] / [Page↑]   zoom avant
  [=] / [Page↓]   zoom arrière
  [R]             réinitialiser la vue
  [T]             afficher / masquer trajectoire
  [S]             afficher / masquer nuage scan
  [Q]             quitter

Usage :
    conda activate cloudspace
    python tools/gaussians_viewer.py Results_frames_magician/20/05_18h33/
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np
import open3d as o3d
import open3d.visualization.gui as gui
import open3d.visualization.rendering as rendering

# ── Chemins ────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "Results_frames_magician/20/05_18h33"

# ── Caméra intrinsèque ────────────────────────────────────────────────────────
FX, FY, CX, CY = 521.82, 521.83, 331.75, 236.73
DEPTH_SCALE = 1000.0
DEPTH_MAX   = 3.0    # sensor_range = 30 MAGICIAN units = 3 m (identique à MAGICIAN)
MASK_ROWS   = (62, 128)  # masque barre IR Orbbec — identique à process_real_frame()

# ── Point de vue (identique à build_viewer) ───────────────────────────────────
VIEW_CAMERA = np.array([0.0, -2.0, 1.50])
VIEW_LOOKAT = np.array([0.0,  0.0, 1.30])
VIEW_UP     = np.array([0.0,  0.0, 1.00])

ARROW_STEP = 5


# ── Helpers ────────────────────────────────────────────────────────────────────

def quat_to_rot(q):
    qx, qy, qz, qw = q
    return np.array([
        [1 - 2*(qy**2 + qz**2),  2*(qx*qy - qz*qw),  2*(qx*qz + qy*qw)],
        [2*(qx*qy + qz*qw),  1 - 2*(qx**2 + qz**2),  2*(qy*qz - qx*qw)],
        [2*(qx*qz - qy*qw),      2*(qy*qz + qx*qw),  1 - 2*(qx**2 + qy**2)],
    ])


def lerp_color(t):
    return [float(t), 0.15, float(1.0 - t)]


def load_scan_frame(entry):
    """Identique à build_viewer.load_frame — projette depth → nuage monde."""
    depth_raw = cv2.imread(str(PROJECT_ROOT / entry["depth_path"]), cv2.IMREAD_UNCHANGED)
    if depth_raw is None:
        return np.zeros((0, 3)), np.zeros((0, 3))

    depth_m = depth_raw.astype(np.float32) / DEPTH_SCALE
    depth_m[MASK_ROWS[0]:MASK_ROWS[1], :] = 0.0
    depth_m[depth_m > DEPTH_MAX] = 0.0

    h, w = depth_m.shape
    u, v = np.meshgrid(np.arange(w), np.arange(h))
    mask = depth_m > 0
    z = depth_m[mask]
    pts_cam = np.stack([(u[mask] - CX) * z / FX,
                        (v[mask] - CY) * z / FY,
                        z], axis=1)

    R = quat_to_rot(entry["quaternion"])
    t = np.array(entry["translation"])
    pts_world = (R @ pts_cam.T).T + t

    bgr = cv2.imread(str(PROJECT_ROOT / entry["rgb_path"]))
    if bgr is not None:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        colors = rgb[mask] / 255.0
    else:
        colors = np.full((len(pts_world), 3), 0.55)

    return pts_world, colors


# ── Chargement ─────────────────────────────────────────────────────────────────

data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATA_DIR
gaussians_dir = data_dir / "imagined_gaussians"
log_path      = data_dir / "scan_log.json"

if not gaussians_dir.exists():
    print(f"Dossier imagined_gaussians introuvable : {gaussians_dir}")
    sys.exit(1)

ply_files = sorted(gaussians_dir.glob("step_*.ply"))
N = len(ply_files)
if N == 0:
    print(f"Aucun fichier step_XXXX.ply dans {gaussians_dir}")
    sys.exit(1)

with open(log_path) as f:
    log = json.load(f)
# Une frame scan par step (peut être moins de frames que de steps si loop)
log_n = min(N, len(log))

print(f"Chargement de {N} steps ({gaussians_dir.name}) + {log_n} frames scan…")

# ── Imagined gaussians : chargé + converti en coordonnées ROS (mètres) ────────
# MAGICIAN convention ZX (scene_scale_factor=10) :
#   x_ros = Z_mag / 10,  y_ros = X_mag / 10,  z_ros = Y_mag / 10
def magician_to_ros(pts):
    """(N,3) MAGICIAN units → (N,3) ROS metres."""
    return np.stack([pts[:, 2] / 10, pts[:, 0] / 10, pts[:, 1] / 10], axis=1)

gaussian_pcds = []
for p in ply_files:
    raw = o3d.io.read_point_cloud(str(p))
    if len(raw.points) > 0:
        pts_ros = magician_to_ros(np.asarray(raw.points))
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(pts_ros)
        pcd.colors = raw.colors
    else:
        pcd = raw
    gaussian_pcds.append(pcd)
    print(f"  {p.name}  {len(pcd.points):>6,} gaussians", end="\r", flush=True)
print(f"\n{N} PLY chargés (coordonnées ROS)")

# ── Nuage scan : projection depth exactement comme build_viewer ───────────────
scan_pts  = []
scan_cols = []
for i in range(log_n):
    pts, cols = load_scan_frame(log[i])
    scan_pts.append(pts)
    scan_cols.append(cols)
    print(f"  scan {i+1:02d}/{log_n}  ({len(pts):,} pts)", end="\r", flush=True)
print(f"\nScan chargé — {sum(len(p) for p in scan_pts):,} pts au total")

# Padder si N > log_n (replay avec loop=True côté capture)
while len(scan_pts) < N:
    idx = len(scan_pts) % log_n
    scan_pts.append(scan_pts[idx])
    scan_cols.append(scan_cols[idx])

# ── Trajectoire : positions scan, sphères, flèches ────────────────────────────
positions      = np.array([np.array(log[i % len(log)]["translation"][:3]) for i in range(N)])
rotations_list = [quat_to_rot(log[i % len(log)]["quaternion"]) for i in range(N)]

_z_default   = np.array([0.0, 0.0, 1.0])
sphere_meshes = []
arrow_meshes  = []

for _i in range(N):
    _color = lerp_color(_i / max(N - 1, 1))
    _s = o3d.geometry.TriangleMesh.create_sphere(radius=0.04)
    _s.translate(positions[_i])
    _s.paint_uniform_color(_color)
    sphere_meshes.append(_s)

    if _i % ARROW_STEP == 0:
        _z_world = rotations_list[_i][:, 2]
        _arrow = o3d.geometry.TriangleMesh.create_arrow(
            cylinder_radius=0.012, cone_radius=0.012 * 2.2,
            cylinder_height=0.20 * 0.72, cone_height=0.20 * 0.28,
        )
        _axis = np.cross(_z_default, _z_world)
        _a_norm = np.linalg.norm(_axis)
        if _a_norm > 1e-6:
            _angle = np.arccos(np.clip(np.dot(_z_default, _z_world), -1.0, 1.0))
            _arrow.rotate(
                o3d.geometry.get_rotation_matrix_from_axis_angle(_axis / _a_norm * _angle),
                center=[0, 0, 0],
            )
        elif np.dot(_z_default, _z_world) < 0:
            _arrow.rotate(
                o3d.geometry.get_rotation_matrix_from_axis_angle([np.pi, 0, 0]),
                center=[0, 0, 0],
            )
        _arrow.translate(positions[_i])
        _arrow.paint_uniform_color(_color)
        arrow_meshes.append((_i, _arrow))

print(f"{len(sphere_meshes)} sphères + {len(arrow_meshes)} flèches pré-calculées")


# ── App GUI ────────────────────────────────────────────────────────────────────

class GaussiansViewer:
    GAUSS_NAME = "gaussians"
    SCAN_NAME  = "scan"
    TRAJ_NAME  = "traj"
    PATH_NAME  = "path"
    THUMB_RATIO = 0.0   # pas de thumbnail RGB
    ARROW_NAME  = "arrow"

    def __init__(self):
        self.step_idx = 0

        app = gui.Application.instance
        app.initialize()

        self.win = app.create_window(
            "Gaussians viewer  [ESPACE/→] suivant  [←] précédent  "
            "[-/PgUp] zoom+  [=/PgDn] zoom-  [R] reset  [T] traj  [S] scan  [Q] quitter",
            1600, 900,
        )

        self.scene = gui.SceneWidget()
        self.scene.scene = rendering.Open3DScene(self.win.renderer)
        self.scene.scene.set_background([1, 1, 1, 1])
        self.scene.scene.scene.enable_sun_light(False)
        self.scene.scene.scene.enable_indirect_light(False)

        # Matériaux
        self.mat_gauss = rendering.MaterialRecord()
        self.mat_gauss.shader = "defaultUnlit"
        self.mat_gauss.point_size = 6.0   # gaussians bien visibles

        self.mat_scan = rendering.MaterialRecord()
        self.mat_scan.shader = "defaultUnlit"
        self.mat_scan.point_size = 1.5    # scan en fond, discret

        self.mat_path = rendering.MaterialRecord()
        self.mat_path.shader = "defaultUnlit"

        self.mat_traj = rendering.MaterialRecord()
        self.mat_traj.shader = "defaultUnlit"

        self.mat_arrow = rendering.MaterialRecord()
        self.mat_arrow.shader = "defaultUnlit"
        self.mat_arrow.base_color = [1.0, 0.15, 0.0, 1.0]

        # Gaussians step 0
        self.scene.scene.add_geometry(self.GAUSS_NAME, gaussian_pcds[0], self.mat_gauss)

        # Scan accumulé step 0
        pcd0 = self._build_scan_pcd(0)
        self.scene.scene.add_geometry(self.SCAN_NAME, pcd0, self.mat_scan)

        # Flèche direction courante
        arrow0 = self._make_current_arrow(positions[0], rotations_list[0] @ np.array([0, 0, 1]))
        self.scene.scene.add_geometry(self.ARROW_NAME, arrow0, self.mat_arrow)

        # Trajectoire
        self._show_traj  = True
        self._show_scan  = True
        self._traj_added = False
        self._path_added = True
        self.scene.scene.add_geometry(self.PATH_NAME, self._build_path_mesh(0), self.mat_path)

        origin = o3d.geometry.TriangleMesh.create_coordinate_frame(size=0.4)
        self.scene.scene.add_geometry("origin", origin, self.mat_path)

        self._set_camera()
        self._zoom = 1.0

        self.label = gui.Label(self._label_text())
        self.label.text_color = gui.Color(0.8, 0.1, 0.0)

        self.win.add_child(self.scene)
        self.win.add_child(self.label)
        self.win.set_on_layout(self._on_layout)
        self.win.set_on_key(self._on_key)

    # ── Layout ────────────────────────────────────────────────────────────────

    def _on_layout(self, ctx):
        r = self.win.content_rect
        self.scene.frame = r
        margin = 12
        pref = self.label.calc_preferred_size(ctx, gui.Widget.Constraints())
        self.label.frame = gui.Rect(
            r.get_right() - pref.width - margin,
            r.y + margin,
            pref.width,
            pref.height,
        )

    # ── Caméra ────────────────────────────────────────────────────────────────

    def _set_camera(self):
        self.scene.look_at(VIEW_LOOKAT, VIEW_CAMERA, VIEW_UP)

    def _zoom_camera(self, factor):
        self._zoom = max(0.05, min(20.0, self._zoom * factor))
        eye = VIEW_LOOKAT + (VIEW_CAMERA - VIEW_LOOKAT) * self._zoom
        self.scene.look_at(VIEW_LOOKAT, eye, VIEW_UP)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _label_text(self):
        n_g = len(gaussian_pcds[self.step_idx].points)
        pts = np.asarray(gaussian_pcds[self.step_idx].points)
        cols = np.asarray(gaussian_pcds[self.step_idx].colors)
        if n_g > 0:
            n_unseen = int((cols[:, 0] > 0.05).sum())   # rouge → non vu
            n_seen   = n_g - n_unseen
        else:
            n_unseen = n_seen = 0
        return (
            f"Step {self.step_idx + 1:02d} / {N}\n"
            f"{n_g:,} gaussians\n"
            f"  rouge (non vu) : {n_unseen:,}\n"
            f"  bleu  (vu)     : {n_seen:,}"
        )

    def _build_scan_pcd(self, up_to):
        if not scan_pts or len(scan_pts[0]) == 0:
            return o3d.geometry.PointCloud()
        all_pts  = np.vstack(scan_pts[:up_to + 1])
        all_cols = np.vstack(scan_cols[:up_to + 1])
        # Griser légèrement le nuage scan pour ne pas concurrencer les gaussians
        all_cols = all_cols * 0.45 + 0.45
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(all_pts)
        pcd.colors = o3d.utility.Vector3dVector(all_cols)
        return pcd

    @staticmethod
    def _make_current_arrow(origin, direction, length=0.35):
        tip = origin + direction * length
        ls = o3d.geometry.LineSet(
            points=o3d.utility.Vector3dVector([origin, tip]),
            lines=o3d.utility.Vector2iVector([[0, 1]]),
        )
        ls.paint_uniform_color([1.0, 0.15, 0.0])
        return ls

    def _build_traj(self, up_to):
        n  = up_to + 1
        ls = o3d.geometry.LineSet()
        ls.points = o3d.utility.Vector3dVector(positions[:n])
        ls.lines  = o3d.utility.Vector2iVector([[i, i + 1] for i in range(n - 1)])
        ls.colors = o3d.utility.Vector3dVector(
            [lerp_color(i / max(N - 2, 1)) for i in range(n - 1)]
        )
        return ls

    def _build_path_mesh(self, up_to):
        combined = o3d.geometry.TriangleMesh()
        for i in range(up_to + 1):
            combined += sphere_meshes[i]
        for frame_i, mesh in arrow_meshes:
            if frame_i <= up_to:
                combined += mesh
        if len(combined.vertices) > 0:
            combined.compute_vertex_normals()
        return combined

    def _sync_traj_geoms(self):
        want_traj = self._show_traj and self.step_idx >= 1
        want_path = self._show_traj

        if want_traj:
            if self._traj_added:
                self.scene.scene.remove_geometry(self.TRAJ_NAME)
            self.scene.scene.add_geometry(self.TRAJ_NAME, self._build_traj(self.step_idx), self.mat_traj)
            self._traj_added = True
        elif self._traj_added:
            self.scene.scene.remove_geometry(self.TRAJ_NAME)
            self._traj_added = False

        if want_path:
            if self._path_added:
                self.scene.scene.remove_geometry(self.PATH_NAME)
            self.scene.scene.add_geometry(self.PATH_NAME, self._build_path_mesh(self.step_idx), self.mat_path)
            self._path_added = True
        elif self._path_added:
            self.scene.scene.remove_geometry(self.PATH_NAME)
            self._path_added = False

    # ── Navigation ────────────────────────────────────────────────────────────

    def _go_to(self, new_idx):
        if new_idx < 0 or new_idx >= N:
            return
        self.step_idx = new_idx

        # Gaussians du step courant
        self.scene.scene.remove_geometry(self.GAUSS_NAME)
        self.scene.scene.add_geometry(self.GAUSS_NAME, gaussian_pcds[new_idx], self.mat_gauss)

        # Nuage scan accumulé
        if self._show_scan:
            self.scene.scene.remove_geometry(self.SCAN_NAME)
            self.scene.scene.add_geometry(self.SCAN_NAME, self._build_scan_pcd(new_idx), self.mat_scan)

        # Flèche direction courante
        arrow = self._make_current_arrow(positions[new_idx], rotations_list[new_idx] @ np.array([0, 0, 1]))
        self.scene.scene.remove_geometry(self.ARROW_NAME)
        self.scene.scene.add_geometry(self.ARROW_NAME, arrow, self.mat_arrow)

        # Trajectoire
        self._sync_traj_geoms()

        # Label
        self.label.text = self._label_text()
        self.win.set_needs_layout()

        n_g = len(gaussian_pcds[new_idx].points)
        print(f"Step {new_idx+1:02d}/{N}  |  {n_g:,} gaussians  |  pos {positions[new_idx]}")

    # ── Clavier ───────────────────────────────────────────────────────────────

    def _on_key(self, event):
        if event.type != gui.KeyEvent.Type.DOWN:
            return False

        if event.key in (gui.KeyName.SPACE, gui.KeyName.RIGHT):
            self._go_to(self.step_idx + 1)
            return True

        if event.key == gui.KeyName.LEFT:
            self._go_to(self.step_idx - 1)
            return True

        if event.key in (ord('-'), gui.KeyName.PAGE_UP):
            self._zoom_camera(1.15)
            return True

        if event.key in (ord('='), ord('+'), gui.KeyName.PAGE_DOWN):
            self._zoom_camera(0.85)
            return True

        if event.key in (ord('r'), ord('R')):
            self._zoom = 1.0
            self._set_camera()
            return True

        if event.key in (ord('t'), ord('T')):
            self._show_traj = not self._show_traj
            self._sync_traj_geoms()
            return True

        if event.key in (ord('s'), ord('S')):
            self._show_scan = not self._show_scan
            if self._show_scan:
                self.scene.scene.add_geometry(
                    self.SCAN_NAME, self._build_scan_pcd(self.step_idx), self.mat_scan)
            else:
                self.scene.scene.remove_geometry(self.SCAN_NAME)
            return True

        if event.key == gui.KeyName.Q:
            gui.Application.instance.quit()
            return True

        return False

    def run(self):
        gui.Application.instance.run()


print(
    "Touches :\n"
    "  [ESPACE] / [→]  step suivant\n"
    "  [←]             step précédent\n"
    "  [-]  / [PgUp]   zoom avant\n"
    "  [=]  / [PgDn]   zoom arrière\n"
    "  [R]             réinitialiser la vue\n"
    "  [T]             afficher / masquer trajectoire\n"
    "  [S]             afficher / masquer nuage scan\n"
    "  [Q]             quitter"
)
viewer = GaussiansViewer()
viewer.run()
