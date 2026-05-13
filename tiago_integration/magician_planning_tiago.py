"""
TIAGo variant of compute_magician_trajectory.

Changes vs the original function in macarons/testers/magician_planning.py:

  1. (Maillon 5) fill_surface_scene is fed from TSDFFusion.extract_point_cloud()
     when a TSDFFusion instance is provided, instead of voxel_deduplicate(full_pc).
     Falls back to voxel_deduplicate when tsdf=None (simulation / no TSDF).

  2. (earlier) voxel_deduplicate replaces random sub-sampling in the fallback path.

  3. (Maillon 4 — partial) When bridge is provided, navigation to the next pose is
     executed via MagicianTiagoBridge.execute_goal(). update_camera() is called only
     on success, so a failed navigation does not mark the pose as visited.
     Capture (capture_rgbd_with_pose_fk → tsdf.integrate → png_depth_to_pt) is NOT YET
     wired — process_current_frame() still reads simulation frames. Completing Maillon 4
     requires moving the capture into this loop and replacing process_current_frame().

Original function: compute_magician_trajectory
This function:     compute_magician_trajectory_tiago
"""

import sys
import os

# Make the repo root importable when this file is run or imported standalone.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import torch
from macarons.utility.macarons_utils import *          # fill_surface_scene, get_camera_RT, etc.
from macarons.utility.magician_utils import *           # line_segment_*, etc.
from macarons.utility.gaussian_utils import convert_camera_from_pytorch3d_to_gs
from macarons.testers.magician_planning import (        # helpers defined in the original file
    render_gaussian_depth,
    update_gaussian_colors_from_novelty,
    load_current_frame_perfect_depth,
    apply_perfect_depth_simple,
)
from tiago_integration.tsdf_fusion import voxel_deduplicate


def compute_magician_trajectory_tiago(
    params, macarons, camera, gt_scene, surface_scene,
    proxy_scene, covered_scene, mesh, intersector, device, settings,
    test_resolution=0.05, use_perfect_depth_map=False,
    compute_collision=False,
    tsdf=None,
    bridge=None,
):
    """
    Drop-in replacement for compute_magician_trajectory adapted for TIAGo.

    Differences vs the original (macarons/testers/magician_planning.py):

    1. Surface reconstruction source (Maillon 5):
       - If tsdf is provided: fill_surface_scene is fed from tsdf.extract_point_cloud(),
         the TSDF volume built from real RGB-D frames. Points are in ROS map frame
         (metres) and scaled by scene_scale_factor to MAGICIAN internal units.
         Axis permutation ROS→MAGICIAN is pending calibration (see CONVENTIONS.md).
       - If tsdf=None (default, simulation): falls back to voxel_deduplicate(full_pc),
         a spatially uniform downsampling of the accumulated point cloud. This replaces
         the random sub-sampling that was the quality bottleneck in the original.

    2. camera.capture_image(mesh) — Maillon 4, partially wired:
       Navigation is now conditioned on bridge (see Args). Capture is NOT YET replaced —
       process_current_frame() still reads simulation frames from disk. In real deployment
       this will raise an error unless Maillon 4 capture is wired before calling this
       function. Full Maillon 4: capture_rgbd_with_pose_fk() → tsdf.integrate() →
       png_depth_to_pt(). See TIAGO_INTEGRATION.md Maillon 4.

    3. gt_scene.scene_coverage() — real deployment limitation:
       Uses a ground-truth mesh that does not exist in real deployment. This metric
       must be disabled or replaced by a proxy (e.g. TSDF voxel count).
       See TIAGO_INTEGRATION.md section "Ce qui n'est pas encore assez précis".

    Args:
        tsdf:   TSDFFusion instance (optional). When provided, surface reconstruction
                uses the TSDF volume instead of the accumulated point cloud.
        bridge: MagicianTiagoBridge instance (optional). When provided, the function
                navigates the real robot to each planned pose via execute_goal().
                update_camera() is called only if navigation succeeds — a failed
                navigation leaves the pose unmarked so MAGICIAN can retry it.
                When None (default), simulation fallback is used (capture_image on mesh).
        All other arguments are identical to compute_magician_trajectory.

    Returns:
        Identical to compute_magician_trajectory.
    """

    macarons.eval()

    # compute scene_scales
    scene_bbox_x = settings.scene.x_max[0] - settings.scene.x_min[0]
    scene_bbox_y = settings.scene.x_max[1] - settings.scene.x_min[1]
    scene_bbox_z = settings.scene.x_max[2] - settings.scene.x_min[2]
    scene_scale = (scene_bbox_x + scene_bbox_y + scene_bbox_z) / 3.0
    print(f"Scene scale computed: {scene_scale:.2f} (bbox: x={scene_bbox_x:.2f}, y={scene_bbox_y:.2f}, z={scene_bbox_z:.2f})")

    full_pc = torch.zeros(0, 3, device=device)
    full_pc_colors = torch.zeros(0, 3, device=device)
    full_pc_idx = torch.zeros(0, 1, device=device)
    coverage_evolution = []
    pose_i = 0

    def process_current_frame():
        current_frame = load_current_frame_perfect_depth(camera, device)
        depth, mask, error_mask, R, T = apply_perfect_depth_simple(current_frame, device)

        fov_camera = camera.get_fov_camera_from_RT(R_cam=R, T_cam=T)
        X_cam = fov_camera.get_camera_center()

        part_pc, part_pc_features = camera.compute_partial_point_cloud(
            depth=depth, mask=(mask * error_mask).bool(), images=current_frame['rgb'],
            fov_cameras=fov_camera,
            gathering_factor=params.gathering_factor * 2,
            fov_range=params.sensor_range,
        )

        fov_proxy_points, fov_proxy_mask = camera.get_points_in_fov(
            proxy_scene.proxy_points, return_mask=True,
            fov_camera=None, fov_range=params.sensor_range,
        )

        sgn_dists = None
        if fov_proxy_mask.any():
            sgn_dists = camera.get_signed_distance_to_depth_maps(
                pts=fov_proxy_points, depth_maps=depth,
                mask=mask, fov_camera=None,
            )

        return {
            'part_pc': part_pc,
            'part_pc_features': part_pc_features,
            'fov_proxy_points': fov_proxy_points,
            'fov_proxy_mask': fov_proxy_mask,
            'sgn_dists': sgn_dists,
            'X_cam': X_cam,
            'current_frame': current_frame,
        }

    while pose_i <= params.n_poses_in_trajectory:
        if pose_i % 10 == 0:
            print("Processing pose", str(pose_i) + "...")

        camera.fov_camera_0 = camera.fov_camera

        if pose_i > 0 and pose_i % params.recompute_surface_every_n_loop == 0:
            if tsdf is not None:
                # Maillon 5: feed fill_surface_scene from the TSDF reconstruction.
                # tsdf.extract_point_cloud() returns (N, 3) in ROS map frame (metres).
                # Multiply by scene_scale_factor to convert to MAGICIAN internal units.
                #
                # TODO (after axis calibration): apply ROS→MAGICIAN axis permutation.
                #   ROS map: x forward, y left, z UP
                #   MAGICIAN:  x horiz,  y UP,   z horiz
                #   See CONVENTIONS.md — "Calibration axe horizontal MAGICIAN ↔ ROS".
                print("Recomputing surface from TSDF...")
                tsdf_pts = tsdf.extract_point_cloud()                 # (N,3) metres, ROS frame
                tsdf_pts = tsdf_pts.to(device)
                surface_pts = tsdf_pts * params.scene_scale_factor    # → MAGICIAN internal units
            else:
                print("Recomputing surface (voxel-deduplicated)...")
                surface_pts = voxel_deduplicate(full_pc, voxel_size=test_resolution)

            fill_surface_scene(surface_scene, surface_pts,
                               random_sampling_max_size=params.n_gt_surface_points,
                               min_n_points_per_cell_fill=3,
                               progressive_fill=params.progressive_fill,
                               max_n_points_per_fill=params.max_points_per_progressive_fill)

        # TODO Maillon 4: in real deployment (bridge is not None), process_current_frame()
        # reads simulation frames and will fail. Replace with: capture_rgbd_with_pose_fk()
        # → tsdf.integrate() → png_depth_to_pt() executed at the START of each iteration
        # (i.e. after arriving at the current pose, before beam search for the next).
        frame_data = process_current_frame()

        # Update scene
        part_pc_features = torch.zeros(len(frame_data['part_pc']), 1, device=device)
        covered_scene.fill_cells(frame_data['part_pc'], features=part_pc_features)
        surface_scene.fill_cells(frame_data['part_pc'], features=part_pc_features)
        full_pc = torch.vstack((full_pc, frame_data['part_pc']))
        full_pc_colors = torch.vstack((full_pc_colors, frame_data['part_pc_features']))
        part_pc_idx = torch.full((frame_data['part_pc'].shape[0], 1), pose_i, device=device)
        full_pc_idx = torch.vstack((full_pc_idx, part_pc_idx))

        if frame_data['fov_proxy_mask'].any():
            fov_proxy_indices = proxy_scene.get_proxy_indices_from_mask(frame_data['fov_proxy_mask'])
            proxy_scene.fill_cells(frame_data['fov_proxy_points'],
                                   features=fov_proxy_indices.view(-1, 1))

            proxy_scene.update_proxy_view_states(
                camera, frame_data['fov_proxy_mask'],
                signed_distances=frame_data['sgn_dists'],
                distance_to_surface=None,
                X_cam=frame_data['X_cam'],
            )

            proxy_scene.update_proxy_supervision_occ(
                frame_data['fov_proxy_mask'], frame_data['sgn_dists'],
                tol=params.carving_tolerance,
            )
            proxy_scene.update_proxy_out_of_field(frame_data['fov_proxy_mask'])

        surface_scene.set_all_features_to_value(value=1.)

        # Compute coverage gain for evaluation.
        # In real deployment gt_scene has no GT surface points (no mesh exists), so
        # scene_coverage() would return coverage/0 → ZeroDivisionError.
        # We guard against that: when n_gt_pts == 0, substitute a TSDF-based proxy
        # (number of occupied voxels, normalised to [0, 1]) or fall back to 0.
        current_coverage = gt_scene.scene_coverage(
            covered_scene, surface_epsilon=2 * test_resolution * params.scene_scale_factor,
        )
        _, n_gt_pts = current_coverage
        if n_gt_pts > 0:
            current_cov = current_coverage[0].item() if current_coverage[0] != 0. else 0.
        elif tsdf is not None:
            # Proxy metric: fraction of camera grid positions that have been visited.
            n_visited = len(camera.X_cam_history)
            total_poses = (
                settings.camera.pose_l * settings.camera.pose_w * settings.camera.pose_h
            )
            current_cov = min(1.0, n_visited / max(total_poses, 1))
        else:
            current_cov = 0.0
        if pose_i % 5 == 0:
            print("==========current coverage:", current_cov)
        coverage_evolution.append(current_cov / settings.scene.visibility_ratio)

        # Occupancy field prediction
        with torch.no_grad():
            X_world, view_harmonics, occ_probs = compute_scene_occupancy_probability_field(
                params, macarons.scone, camera, surface_scene, proxy_scene, device,
            )
        filtered_X_world = X_world[occ_probs.squeeze() > 0.5]
        n_points = filtered_X_world.shape[0]
        gaussian_means = filtered_X_world
        occ_values = occ_probs[occ_probs.squeeze() > 0.5]

        gaussian_opacities = occ_values
        gaussian_scales = torch.ones(n_points, 3, device=device) * (0.7154 / 2)
        gaussian_rotations = torch.tensor(
            [[1, 0, 0, 0]], device=device, dtype=torch.float32
        ).repeat(n_points, 1)
        novelty_values = torch.zeros(n_points, device=device)
        gaussian_colors = update_gaussian_colors_from_novelty(novelty_values)

        if pose_i == 0:
            sample_X_cam = camera.X_cam_history[0].view(1, 3)
            sample_V_cam = camera.V_cam_history[0].view(1, 2)
            R_sample, T_sample = get_camera_RT(sample_X_cam, sample_V_cam)
            sample_camera = FoVPerspectiveCameras(
                R=R_sample, T=T_sample, zfar=camera.zfar, device=device,
            )
            K_matrix = sample_camera.get_projection_transform().get_matrix().transpose(-1, -2)

        novelty_values = torch.zeros(n_points, device=device)
        history_length = len(camera.X_cam_history)

        for cam_idx in range(history_length):
            current_X_cam = camera.X_cam_history[cam_idx]
            current_V_cam = camera.V_cam_history[cam_idx]
            X_cam = current_X_cam.view(1, 3)
            V_cam = current_V_cam.view(1, 2)
            R_cam, T_cam = get_camera_RT(X_cam, V_cam)
            current_fov_camera = FoVPerspectiveCameras(
                R=R_cam, T=T_cam, zfar=camera.zfar, device=device,
            )
            current_fov_camera.K = K_matrix

            gs_cameras = convert_camera_from_pytorch3d_to_gs(
                current_fov_camera,
                height=camera.image_height,
                width=camera.image_width,
                device=device,
            )
            gs_camera = gs_cameras[0]

            with torch.no_grad():
                rendered_depth, _ = render_gaussian_depth(
                    gaussian_means=gaussian_means,
                    gaussian_opacities=gaussian_opacities,
                    gaussian_scales=gaussian_scales,
                    gaussian_rotations=gaussian_rotations,
                    gaussian_colors=gaussian_colors,
                    gs_camera=gs_camera,
                    device=device,
                    bg_color=torch.tensor([1.0, 1.0, 1.0], device=device),
                    kernel_size=0.01,
                )
                current_depth_map = rendered_depth[0]

                current_visible_mask = camera.check_point_visibility_from_depth(
                    filtered_X_world, current_fov_camera, current_depth_map,
                    depth_tolerance=1.0,
                )
                novelty_values[current_visible_mask] = 1.0

        print(f"historical: {novelty_values.sum().item()}/{n_points}")

        # Beam Search
        remaining_steps = params.n_poses_in_trajectory + 1 - history_length
        print(f"Beam search remain: {remaining_steps} steps")

        initial_pose_idx = camera.cam_idx
        beams = [{
            'trajectory': [],
            'novelty_values': novelty_values.clone(),
            'score': novelty_values.sum().item(),
            'total_coverage_gain': 0.0,
            'current_pose_idx': initial_pose_idx,
        }]

        beam_width = params.beam_width
        for bs_i in range(params.beam_steps):
            print(f"Beam search step {bs_i + 1}/{params.beam_steps}")

            all_candidates = []

            for beam in beams:
                neighbor_indices = camera.get_neighboring_poses(
                    pose_idx=beam['current_pose_idx'],
                )
                valid_neighbors = camera.get_valid_neighbors(
                    neighbor_indices=neighbor_indices, mesh=mesh,
                )

                rendering_candidate = []
                idx_candidate = []

                current_pose, _ = camera.get_pose_from_idx(beam['current_pose_idx'])
                X_current, _, _ = camera.get_camera_parameters_from_pose(current_pose)
                current_loc = X_current[0].cpu().numpy()

                for row in valid_neighbors:
                    neighbor_pose, _ = camera.get_pose_from_idx(row)
                    X_neighbor, V_neighbor, fov_neighbor = camera.get_camera_parameters_from_pose(
                        neighbor_pose,
                    )
                    target_loc = X_neighbor[0].cpu().numpy()

                    if bs_i == 0:
                        # Skip poses where the straight path crosses the mesh.
                        # In real deployment intersector is None (no mesh), so we
                        # conservatively allow all poses and rely on occupied_pose.pt
                        # + MoveBase obstacle avoidance instead.
                        if intersector is not None and line_segment_mesh_intersection(
                            current_loc, target_loc, intersector
                        ):
                            continue
                    else:
                        if line_segment_intersects_point_cloud_region(
                            filtered_X_world, X_current[0], X_neighbor[0],
                        ):
                            continue

                    rendering_candidate.append(fov_neighbor)
                    idx_candidate.append(row)

                if len(rendering_candidate) == 0:
                    continue

                for j, pose_idx in enumerate(idx_candidate):
                    fov_camera = rendering_candidate[j]
                    fov_camera.K = K_matrix

                    gs_cameras = convert_camera_from_pytorch3d_to_gs(
                        fov_camera,
                        height=camera.image_height,
                        width=camera.image_width,
                        device=device,
                    )
                    gs_camera = gs_cameras[0]

                    current_novelty = beam['novelty_values']
                    gaussian_colors = update_gaussian_colors_from_novelty(current_novelty)

                    with torch.no_grad():
                        rendered_depth, rendered_image = render_gaussian_depth(
                            gaussian_means=gaussian_means,
                            gaussian_opacities=gaussian_opacities,
                            gaussian_scales=gaussian_scales,
                            gaussian_rotations=gaussian_rotations,
                            gaussian_colors=gaussian_colors,
                            gs_camera=gs_camera,
                            device=device,
                            bg_color=torch.tensor([1.0, 1.0, 1.0], device=device),
                            kernel_size=0.01,
                        )
                        depth_map = rendered_depth[0]

                        visible_mask = camera.check_point_visibility_from_depth(
                            filtered_X_world, fov_camera, depth_map, depth_tolerance=1.0,
                        )

                        valid_depth_mask = depth_map > 0
                        rgb_image = rendered_image
                        grayscale = rgb_image.mean(dim=0)

                        depth_threshold = scene_scale / 2.0

                        if valid_depth_mask.any():
                            nb_observed_pts_per_pixel = (depth_map / depth_threshold) ** 2
                            depth_weight = nb_observed_pts_per_pixel.clamp_max(1.0)
                            coverage_gain = (
                                grayscale * depth_weight * valid_depth_mask.float()
                            ).sum().item()
                        else:
                            coverage_gain = 0.0

                        new_novelty = current_novelty.clone()
                        new_novelty[visible_mask] = 1.0

                        new_total_coverage_gain = beam['total_coverage_gain'] + coverage_gain

                        all_candidates.append({
                            'trajectory': beam['trajectory'] + [pose_idx],
                            'novelty_values': new_novelty,
                            'coverage_gain': coverage_gain,
                            'total_coverage_gain': new_total_coverage_gain,
                            'current_pose_idx': pose_idx,
                        })

            if len(all_candidates) == 0:
                print("No valid candidates found!")
                break

            all_candidates.sort(key=lambda x: x['total_coverage_gain'], reverse=True)
            beams = all_candidates[:beam_width]
            print(f"Top {min(beam_width, len(all_candidates))} beams selected from {len(all_candidates)} candidates")

        if len(beams) > 0:
            best_beam = beams[0]
            best_trajectory = best_beam['trajectory']
        else:
            print("No valid trajectory found!")
            break

        next_idx = best_trajectory[0]
        next_pose, _ = camera.get_pose_from_idx(next_idx)
        print(f"move one step: pose_idx = {next_idx}")

        if bridge is not None:
            # Real TIAGo deployment — Maillon 4 (navigation wired, capture TODO).
            success = bridge.execute_goal(tuple(next_pose.cpu().numpy()))
            if success:
                camera.update_camera(next_idx)
                # TODO Maillon 4: capture_rgbd_with_pose_fk() → tsdf.integrate() → png_depth_to_pt()
            else:
                print(f"[Maillon4] Navigation failed for pose {next_idx.tolist()} — not marked visited.")
        else:
            # Simulation fallback.
            interpolation_step = 1
            for i in range(camera.n_interpolation_steps):
                camera.update_camera(next_idx, interpolation_step=interpolation_step)
                camera.capture_image(mesh)
                interpolation_step += 1

        pose_i += 1

    print("Coverage Evolution:", coverage_evolution)

    return (
        coverage_evolution,
        camera.X_cam_history,
        camera.V_cam_history,
        full_pc,
        full_pc_colors,
        full_pc_idx,
    )
