# MAGICIAN on TIAGo: active 3D reconstruction of a real room with a mobile robot

Can an active mapping planner that was only tested in simulation drive a real robot and reconstruct a real room?

Student project, École nationale des ponts et chaussées, February to June 2026, supervised by Vincent Lepetit (IMAGINE lab).
Team: Aubin Gouhot, Antoine Salomon, Faustine Delorme, Juan Carlos Prieto Calderon.

**[Project page](https://aubinght.github.io/magician-tiago/)** · **[Code guide](CODE.md)** · **[Poster (PDF)](docs/poster-magician-tiago.pdf)** · **[Slides (PDF, French)](docs/slides-magician-tiago-fr.pdf)** · **[Report (PDF, French)](docs/report-magician-tiago-fr.pdf)**

![TIAGo in the room](docs/images/tiago-in-room.jpg)

## The idea

[MAGICIAN](https://arxiv.org/abs/2603.22650) (Shiyao Li, Antoine Guédon, Shizhe Chen, Vincent Lepetit, CVPR 2026) chooses where a camera should go next to reconstruct a scene in 3D.
It imagines the parts of the scene it has not seen yet as 3D Gaussians, scores each candidate view by rendering them, and plans several steps ahead with a beam search.
The paper validates it in simulation, with a virtual camera, perfect depth and exact poses.

Our goal was to run it on a real [PAL TIAGo](https://pal-robotics.com/robot/tiago/) robot and reconstruct a real classroom at the École nationale des ponts et chaussées.

![MAGICIAN pipeline, figure 2 of the paper](docs/images/pipeline-magician.jpg)

*Figure 2 of the MAGICIAN paper.*

## What changes on a real robot

| In simulation | On TIAGo |
|---|---|
| Virtual camera, exact pose | Mobile base and tilting head, pose from odometry and RTAB-Map, with drift |
| Perfect synthetic depth | Orbbec Astra S RGB-D sensor, depth usable from 0.3 to 3.0 m, with artifacts |
| Every chosen view is reachable | Obstacles, unreachable poses, navigation that stops halfway |
| Reconstruction from a known mesh | Incremental fusion of real frames, no ground truth |

## What we built

- **A bridge between MAGICIAN and ROS.** The planner runs on a laptop with a GPU. The robot is driven over SSH with small Python scripts executed in its ROS environment: move the base, tilt the head, take an RGB-D frame and read the camera pose.
- **Frame conventions.** MAGICIAN and ROS use different axes and scales. Camera poses chosen by the planner are converted into base and head commands: axes swapped, scale factor, inverted sign on the head tilt, camera offset applied after the rotation.
- **Reconstruction pipeline.** Each RGB-D frame is turned into a point cloud and fused in a TSDF volume with Open3D (1 cm voxels), using the poses given by RTAB-Map.
- **The planning loop on real frames.** MAGICIAN's loop was rewritten so that each step navigates, captures, integrates the frame and feeds it back to the planner. A dry run mode replays a recorded scan without the robot.
- **Sensor artifact.** The Astra S produces a horizontal band of false, flat depth in the top rows of the depth image, at a position that changes from one frame to the next. In 3D it shows up as a ghost wall. We found it after the first long run, annotated the frames by hand, and now mask these rows and cap the depth at 3 m before fusion.

![RGB frame](docs/images/artifact-rgb.jpg) ![Depth frame with the band](docs/images/artifact-depth.png)

![Ghost plane in the reconstruction](docs/images/ghost-plane.gif)

- **Registration.** We tried colored ICP to refine the poses between frames. On two test pairs it moved the frames by about 14 cm when the robot had moved 5 cm, with few correspondences, so it was not reliable. We kept the SLAM poses.

## Result

The reference run (20 May 2026) lasted 64 minutes. TIAGo chained 86 viewpoints chosen by MAGICIAN with no human intervention and went around the room.
The TSDF reconstruction, recomputed after the run with the band mask, has 1,666,491 points (1 cm voxels, 3 m range).

![Reconstructed room, view 1](docs/images/final-view-1.png)
![Reconstructed room, view 2](docs/images/final-view-2.png)

Two sources of error remain: the noise of the depth sensor, and the pose drift over a long run, which doubles some walls.

After the run we tried three things to go further, all after acquisition rather than in the planning loop:

- [MASt3R](https://github.com/naver/mast3r) on the 86 images (100 pairs, 15 of them loop closures, limited by the GPU) gives consistent poses and a denser cloud, 3.98 million points at 1 cm.
- [MapAnything](https://github.com/facebookresearch/map-anything) for RGB-only depth: about 90 % of valid pixels instead of half, but MAGICIAN and MapAnything together need about 12 GB of GPU memory, and we had 7.6 GB.
- UniDepth v2: lighter, but too noisy once the frames are merged.

The logs of the real acquisitions (13 May, 19 May, 20 May and 3 June 2026) are in [`runs/`](runs/). The code, how it is organised and how to run it are described in [`CODE.md`](CODE.md).

## What I did

I worked on the TIAGo simulation set up at the start, the communication between the robot and the model, the frame conventions, the full reconstruction chain from RGB-D frames to the TSDF volume, the planning loop on real frames, the sensor artifact and the post-processing experiments. I also maintained this repository.

The TIAGo simulation is not in this repository. It was lost with the Linux partition of the lab machine before MAGICIAN was first run in it, and we did not rebuild it. See the "Simulation" section of [`CODE.md`](CODE.md).

## Credits

MAGICIAN and its code are the work of Shiyao Li and co-authors. Thanks to Shiyao Li for walking us through the code, and to Vincent Lepetit for supervising the project.

```bibtex
@inproceedings{li2026magician,
  author = "Shiyao Li and Antoine Guédon and Shizhe Chen and Vincent Lepetit",
  title = {{MAGICIAN: Efficient Long-Term Planning with Imagined Gaussians for Active Mapping}},
  booktitle = {{Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)}},
  year = 2026
}
```

Contact: Aubin Gouhot, aubin.gouhot@gmail.com
