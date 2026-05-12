from .tsdf_fusion import TSDFFusion, voxel_deduplicate

__all__ = ["TSDFFusion", "voxel_deduplicate", "compute_magician_trajectory_tiago"]


def compute_magician_trajectory_tiago(*args, **kwargs):
	"""Lazy import to avoid pulling heavy planning deps when unused."""
	from .magician_planning_tiago import compute_magician_trajectory_tiago as _impl

	return _impl(*args, **kwargs)
