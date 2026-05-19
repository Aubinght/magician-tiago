"""
live_viewer.py — Visualisation 3D temps réel du TSDF pendant la boucle MAGICIAN.

Ouvre une fenêtre Open3D non-bloquante qui se rafraîchit après chaque
intégration.  La fenêtre est "gelée" pendant la navigation (normal) et
redevient interactive entre les poses.

Usage dans run_real.py :
    viewer = LiveViewer()
    compute_magician_trajectory_tiago(..., live_viewer=viewer)
    viewer.close()
"""

from __future__ import annotations

import numpy as np
import open3d as o3d

from tiago_integration.tsdf_fusion import TSDFFusion


class LiveViewer:
    """
    Fenêtre Open3D non-bloquante mise à jour après chaque capture TSDF.

    Instancier avant la boucle, passer à compute_magician_trajectory_tiago,
    fermer après.
    """

    def __init__(self, title: str = "MAGICIAN — Live 3D View",
                 width: int = 1024, height: int = 768) -> None:
        self._vis = o3d.visualization.Visualizer()
        self._vis.create_window(window_name=title, width=width, height=height)

        self._pcd = o3d.geometry.PointCloud()
        self._vis.add_geometry(self._pcd)

        opt = self._vis.get_render_option()
        opt.point_size = 2.0
        opt.background_color = np.array([0.1, 0.1, 0.1])

        self._first = True

    # ------------------------------------------------------------------

    def update(self, tsdf: TSDFFusion, label: str = "") -> None:
        """
        Extrait le nuage coloré du TSDF et rafraîchit la fenêtre.
        Appeler après chaque integrate_capture() réussie.
        """
        pcd = _extract_colored(tsdf)
        n = len(pcd.points)

        if n == 0:
            self._vis.poll_events()
            self._vis.update_renderer()
            return

        self._pcd.points = pcd.points
        self._pcd.colors = pcd.colors if pcd.has_colors() else pcd.points  # fallback sans couleur

        self._vis.update_geometry(self._pcd)

        if self._first:
            self._vis.reset_view_point(True)
            self._first = False

        self._vis.poll_events()
        self._vis.update_renderer()

        tag = f" — {label}" if label else ""
        print(f"[LiveView] {n:,} points{tag}")

    def close(self) -> None:
        """Ferme la fenêtre proprement."""
        self._vis.destroy_window()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_colored(tsdf: TSDFFusion) -> o3d.geometry.PointCloud:
    """Extrait un o3d.geometry.PointCloud coloré depuis TSDFFusion."""
    if tsdf.use_gpu:
        pcd_t = tsdf._vbg.extract_point_cloud(weight_threshold=0.5)
        return pcd_t.to_legacy()
    else:
        return tsdf._volume.extract_point_cloud()
