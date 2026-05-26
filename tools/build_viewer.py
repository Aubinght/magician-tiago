#!/usr/bin/env python3
"""
Viewer frame-par-frame : nuage de points en construction.

Charge toutes les frames au démarrage (~20 s), puis navigation instantanée.
Affiche :
  - Nuage de points accumulé
  - Trajectoire caméra bleu→rouge (comme visualize_run)
  - Sphères aux positions visitées + flèches de direction optique
  - Image RGB courante bas-droite
  - Label frame / tilt haut-droite

Touches :
  [ESPACE] / [→]  frame suivante
  [←]             frame précédente
  [-] / [Page↑]   zoom avant
  [=] / [Page↓]   zoom arrière
  [R]             réinitialiser la vue
  [T]             afficher / masquer trajectoire
  [Q]             quitter

Usage :
    python3 tools/build_viewer.py \
        Results_frames_magician/20/05_18h33/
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

# ── Caméra intrinsèque ─────────────────────────────────────────────────────────
FX, FY, CX, CY = 521.82, 521.83, 331.75, 236.73
DEPTH_SCALE = 1000.0
DEPTH_MAX   = 3.0
MASK_ROWS   = (0, 128)

# ── Point de vue fixe (repère ROS map, mètres) ────────────────────────────────
VIEW_CAMERA = np.array([0.0, -2.0, 1.50])
VIEW_LOOKAT = np.array([0.0,  0.0, 1.30])
VIEW_UP     = np.array([0.0,  0.0, 1.00])

ARROW_STEP = 5   # une flèche optique tous les N frames


# ── Helpers ────────────────────────────────────────────────────────────────────

def quat_to_rot(q):
    qx, qy, qz, qw = q
    return np.array([
        [1 - 2*(qy**2 + qz**2),  2*(qx*qy - qz*qw),  2*(qx*qz + qy*qw)],
        [2*(qx*qy + qz*qw),  1 - 2*(qx**2 + qz**2),  2*(qy*qz - qx*qw)],
        [2*(qx*qz - qy*qw),      2*(qy*qz + qx*qw),  1 - 2*(qx**2 + qy**2)],
    ])


def lerp_color(t):
    """t ∈ [0,1] → bleu (début) → rouge (fin)."""
    return [float(t), 0.15, float(1.0 - t)]


def load_frame(entry):
    depth_raw = cv2.imread(str(PROJECT_ROOT / entry["depth_path"]), cv2.IMREAD_UNCHANGED)
    if depth_raw is None:
        return np.zeros((0, 3)), np.zeros((0, 3))

    depth_m = depth_raw.astype(np.float32) / DEPTH_SCALE
    depth_m[MASK_ROWS[0]:MASK_ROWS[1], :] = 0.0
    depth_m[depth_m > DEPTH_MAX] = 0.0

    bgr = cv2.imread(str(PROJECT_ROOT / entry["rgb_path"]))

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

    if bgr is not None:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        colors = rgb[mask] / 255.0
    else:
        colors = np.full((len(pts_world), 3), 0.6)

    return pts_world, colors


# ── Chargement ─────────────────────────────────────────────────────────────────

data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATA_DIR
log_path = data_dir / "scan_log.json"

with open(log_path) as f:
    log = json.load(f)
log = log[:85]
N = len(log)

print(f"Chargement de {N} frames depuis {data_dir.name}...")
frame_pts  = []
frame_cols = []
frame_imgs = []
for i, entry in enumerate(log):
    pts, cols = load_frame(entry)
    frame_pts.append(pts)
    frame_cols.append(cols)
    bgr = cv2.imread(str(PROJECT_ROOT / entry["rgb_path"]))
    if bgr is not None:
        frame_imgs.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    else:
        frame_imgs.append(np.zeros((480, 640, 3), dtype=np.uint8))
    print(f"  {i+1:02d}/{N}  ({len(pts):,} pts)", end="\r", flush=True)
print(f"\nPrêt — {sum(len(p) for p in frame_pts):,} points au total")

# ── Trajectoire : positions, rotations, sphères, flèches (pré-calculées) ──────

positions      = np.array([np.array(e["translation"][:3]) for e in log])
rotations_list = [quat_to_rot(e["quaternion"]) for e in log]

print("Pré-calcul géométries trajectoire...")
_z_default   = np.array([0.0, 0.0, 1.0])
sphere_meshes = []
arrow_meshes  = []   # list of (frame_idx, mesh)

for _i in range(N):
    _color = lerp_color(_i / max(N - 1, 1))

    _s = o3d.geometry.TriangleMesh.create_sphere(radius=0.04)
    _s.translate(positions[_i])
    _s.paint_uniform_color(_color)
    sphere_meshes.append(_s)

    if _i % ARROW_STEP == 0:
        _z_world = rotations_list[_i][:, 2]
        _arrow = o3d.geometry.TriangleMesh.create_arrow(
            cylinder_radius=0.012,
            cone_radius=0.012 * 2.2,
            cylinder_height=0.20 * 0.72,
            cone_height=0.20 * 0.28,
        )
        _axis   = np.cross(_z_default, _z_world)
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

print(f"  {len(sphere_meshes)} sphères + {len(arrow_meshes)} flèches pré-calculées")


# ── App GUI ────────────────────────────────────────────────────────────────────

class BuildViewer:
    ARROW_NAME  = "arrow"    # flèche direction courante (orange)
    CLOUD_NAME  = "cloud"
    TRAJ_NAME   = "traj"     # lineset trajectoire bleu→rouge
    PATH_NAME   = "path"     # sphères + flèches historique bleu→rouge
    THUMB_RATIO = 0.22       # fraction de la largeur fenêtre
    IMG_ASPECT  = 4 / 3      # 640 × 480

    def __init__(self):
        self.frame_idx = 0

        app = gui.Application.instance
        app.initialize()

        self.win = app.create_window(
            "Build viewer  [ESPACE/→] suivant  [←] précédent  [-/PgUp] zoom+  [=/PgDn] zoom-  [R] reset vue  [T] traj  [Q] quitter",
            1600, 900)

        # ── 3D scene ──
        self.scene = gui.SceneWidget()
        self.scene.scene = rendering.Open3DScene(self.win.renderer)
        self.scene.scene.set_background([1, 1, 1, 1])
        self.scene.scene.scene.enable_sun_light(False)
        self.scene.scene.scene.enable_indirect_light(False)

        mat_pts = rendering.MaterialRecord()
        mat_pts.shader = "defaultUnlit"
        mat_pts.point_size = 2.0

        mat_arrow = rendering.MaterialRecord()
        mat_arrow.shader = "defaultUnlit"
        mat_arrow.base_color = [1.0, 0.15, 0.0, 1.0]

        mat_traj = rendering.MaterialRecord()
        mat_traj.shader = "defaultUnlit"

        mat_path = rendering.MaterialRecord()
        mat_path.shader = "defaultUnlit"

        # Nuage initial (frame 0)
        init_pcd = o3d.geometry.PointCloud()
        init_pcd.points = o3d.utility.Vector3dVector(frame_pts[0])
        init_pcd.colors = o3d.utility.Vector3dVector(frame_cols[0])
        self.scene.scene.add_geometry(self.CLOUD_NAME, init_pcd, mat_pts)

        # Flèche direction courante (frame 0)
        entry0 = log[0]
        t0 = np.array(entry0["translation"])
        R0 = quat_to_rot(entry0["quaternion"])
        arrow0 = self._make_current_arrow(t0, R0 @ np.array([0, 0, 1]))
        self.scene.scene.add_geometry(self.ARROW_NAME, arrow0, mat_arrow)

        # État trajectoire
        self._show_traj  = True
        self._traj_added = False   # TRAJ_NAME absent à la frame 0 (AABB vide → crash Filament)
        self._path_added = True

        # Sphères + flèches historique (frame 0)
        self.scene.scene.add_geometry(self.PATH_NAME, self._build_path_mesh(0), mat_path)

        # Repère origine ROS map
        origin = o3d.geometry.TriangleMesh.create_coordinate_frame(size=0.4)
        self.scene.scene.add_geometry("origin", origin, mat_path)

        self._set_camera()

        # ── Label index haut-droite ──
        self.label = gui.Label(self._label_text())
        self.label.text_color = gui.Color(0.8, 0.1, 0.0)

        # ── Image RGB bas-droite ──
        self.img_widget = gui.ImageWidget()
        self._update_img_widget(0)

        self.win.add_child(self.scene)
        self.win.add_child(self.label)
        self.win.add_child(self.img_widget)
        self.win.set_on_layout(self._on_layout)
        self.win.set_on_key(self._on_key)

        self.mat_pts   = mat_pts
        self.mat_arrow = mat_arrow
        self.mat_traj  = mat_traj
        self.mat_path  = mat_path
        self._zoom     = 1.0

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

        thumb_w = int(r.width * self.THUMB_RATIO)
        thumb_h = int(thumb_w / self.IMG_ASPECT)
        self.img_widget.frame = gui.Rect(
            r.get_right() - thumb_w - margin,
            r.get_bottom() - thumb_h - margin,
            thumb_w,
            thumb_h,
        )

    # ── Camera ────────────────────────────────────────────────────────────────

    def _set_camera(self):
        self.scene.look_at(VIEW_LOOKAT, VIEW_CAMERA, VIEW_UP)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _zoom_camera(self, factor):
        self._zoom = max(0.05, min(20.0, self._zoom * factor))
        eye = VIEW_LOOKAT + (VIEW_CAMERA - VIEW_LOOKAT) * self._zoom
        self.scene.look_at(VIEW_LOOKAT, eye, VIEW_UP)

    def _sync_traj_geoms(self):
        """Ajoute/retire/met à jour TRAJ_NAME et PATH_NAME selon _show_traj et frame_idx."""
        want_traj = self._show_traj and self.frame_idx >= 1
        want_path = self._show_traj

        if want_traj:
            if self._traj_added:
                self.scene.scene.remove_geometry(self.TRAJ_NAME)
            self.scene.scene.add_geometry(self.TRAJ_NAME, self._build_traj(self.frame_idx), self.mat_traj)
            self._traj_added = True
        elif self._traj_added:
            self.scene.scene.remove_geometry(self.TRAJ_NAME)
            self._traj_added = False

        if want_path:
            if self._path_added:
                self.scene.scene.remove_geometry(self.PATH_NAME)
            self.scene.scene.add_geometry(self.PATH_NAME, self._build_path_mesh(self.frame_idx), self.mat_path)
            self._path_added = True
        elif self._path_added:
            self.scene.scene.remove_geometry(self.PATH_NAME)
            self._path_added = False

    def _update_img_widget(self, idx):
        self.img_widget.update_image(
            o3d.geometry.Image(np.ascontiguousarray(frame_imgs[idx])))

    def _label_text(self):
        entry = log[self.frame_idx]
        tilt  = np.degrees(entry.get("commanded_tilt_rad") or 0.0)
        return f"Frame {self.frame_idx + 1:02d} / {N}   tilt {tilt:+.0f}°"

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
        """LineSet trajectoire frames 0..up_to (bleu→rouge). up_to >= 1 requis."""
        n  = up_to + 1
        ls = o3d.geometry.LineSet()
        ls.points = o3d.utility.Vector3dVector(positions[:n])
        ls.lines  = o3d.utility.Vector2iVector([[i, i + 1] for i in range(n - 1)])
        ls.colors = o3d.utility.Vector3dVector(
            [lerp_color(i / max(N - 2, 1)) for i in range(n - 1)]
        )
        return ls

    def _build_path_mesh(self, up_to):
        """Merge sphères + flèches pré-calculées pour frames 0..up_to."""
        combined = o3d.geometry.TriangleMesh()
        for i in range(up_to + 1):
            combined += sphere_meshes[i]
        for frame_i, mesh in arrow_meshes:
            if frame_i <= up_to:
                combined += mesh
        if len(combined.vertices) > 0:
            combined.compute_vertex_normals()
        return combined

    # ── Navigation ────────────────────────────────────────────────────────────

    def _go_to(self, new_idx):
        if new_idx < 0 or new_idx >= N:
            return
        self.frame_idx = new_idx

        # Nuage accumulé
        all_pts  = np.vstack(frame_pts[:new_idx + 1])
        all_cols = np.vstack(frame_cols[:new_idx + 1])
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(all_pts)
        pcd.colors = o3d.utility.Vector3dVector(all_cols)
        self.scene.scene.remove_geometry(self.CLOUD_NAME)
        self.scene.scene.add_geometry(self.CLOUD_NAME, pcd, self.mat_pts)

        # Flèche direction courante
        entry = log[new_idx]
        t = np.array(entry["translation"])
        R = quat_to_rot(entry["quaternion"])
        arrow = self._make_current_arrow(t, R @ np.array([0, 0, 1]))
        self.scene.scene.remove_geometry(self.ARROW_NAME)
        self.scene.scene.add_geometry(self.ARROW_NAME, arrow, self.mat_arrow)

        # Trajectoire + sphères/flèches
        self._sync_traj_geoms()

        # Label + image
        self.label.text = self._label_text()
        self._update_img_widget(new_idx)
        self.win.set_needs_layout()

        tilt = np.degrees(entry.get("commanded_tilt_rad") or 0.0)
        print(f"Frame {new_idx+1:02d}/{N}  |  {len(all_pts):,} pts  |  tilt {tilt:+.0f}°  |  pos {t}")

    # ── Clavier ───────────────────────────────────────────────────────────────

    def _on_key(self, event):
        if event.type != gui.KeyEvent.Type.DOWN:
            return False

        if event.key in (gui.KeyName.SPACE, gui.KeyName.RIGHT):
            self._go_to(self.frame_idx + 1)
            return True

        if event.key == gui.KeyName.LEFT:
            self._go_to(self.frame_idx - 1)
            return True

        if event.key in (ord('-'), gui.KeyName.PAGE_UP):
            self._zoom_camera(1.15)   # zoom avant
            return True

        if event.key in (ord('='), ord('+'), gui.KeyName.PAGE_DOWN):
            self._zoom_camera(0.85)   # zoom arrière
            return True

        if event.key in (ord('r'), ord('R')):
            self._zoom = 1.0
            self._set_camera()
            return True

        if event.key in (ord('t'), ord('T')):
            self._show_traj = not self._show_traj
            self._sync_traj_geoms()
            return True

        if event.key == gui.KeyName.Q:
            gui.Application.instance.quit()
            return True

        return False

    def run(self):
        gui.Application.instance.run()


print(
    "Touches :\n"
    "  [ESPACE] / [→]  frame suivante\n"
    "  [←]             frame précédente\n"
    "  [-]  / [PgUp]   zoom avant\n"
    "  [=]  / [PgDn]   zoom arrière\n"
    "  [R]             réinitialiser la vue\n"
    "  [T]             afficher / masquer trajectoire\n"
    "  [Q]             quitter"
)
viewer = BuildViewer()
viewer.run()
