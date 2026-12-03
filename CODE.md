# Code guide

This repository is a fork of [shiyao-li/MAGICIAN](https://github.com/shiyao-li/MAGICIAN) with everything needed to run the planner on a real PAL TIAGo robot. The project itself is described in the [README](README.md).

Most of our notes, docs and code comments are in French: the project was done at a French school. The two guides at the root are in English.

## Layout

| Path | What it is | Origin |
|---|---|---|
| `macarons/`, `configs/`, `demos/`, `RaDe-GS/` (submodule), `test_*.py`, `evaluation_lmdb.py` | MAGICIAN itself | upstream, with our changes in `macarons/testers/magician_planning.py`, `macarons/utility/macarons_utils.py` and a few other files |
| `tiago_commandes/` | Robot control over SSH, calibration wizard, MAGICIAN to TIAGo bridge (`magician_bridge.py`) | ours |
| `tiago_integration/` | Planning loop on real frames (`magician_planning_tiago.py`), TSDF fusion, pose handling, dry run, manual scan, entry point `run_real.py` | ours |
| `tools/` | Post-processing: refusion, meshes, viewers, videos, MASt3R, MapAnything and UniDepth tests | ours, plus upstream tools |
| `docs/` | Technical notes (bridge, capture, depth artifact, ICP test, output structure, Linux GPU setup), images of the README, poster, project page | ours |
| `runs/` | Logs of the real acquisitions, without the images and point clouds | ours |
| `NOTES.md` | Project notebook: state of each link of the chain, calibrated constants, commands, open problems | ours |
| `README_run_magician_tiago.md` | Checklist before a run in a new room | ours |
| `archive/` | Early TSDF and ICP experiments, a TF probe script and working notes, kept for the record | ours |

## Setup

1. Set up MAGICIAN as described in the [original repository](https://github.com/shiyao-li/MAGICIAN): conda environment, RaDe-GS submodules, pretrained weights.
2. Our Linux GPU setup (tested on an RTX 2070 with 7.6 GB) is in `docs/linux_gpu_setup.md` and `tiago_integration/README.md`.
3. The robot side (SSH access, calibration of the bridge) is in `tiago_commandes/README.md`.

## Simulation

There is no simulation in this repository. In parallel with the first tests on the real robot, we set up a TIAGo simulation on a Linux machine lent by our supervisor: first an open-source version (a generic TIAGo with a round base, different from ours), then the official robot image (ISO disk) that PAL Robotics gave us on request, which matches our robot. It ran, and we could drive the simulated TIAGo with the same Python scripts as the real one. The partition was erased when the machine was shut down to be moved, with MAGICIAN already set up in it but not yet run, and we chose to spend the remaining time on the real robot. To rebuild it, ask PAL Robotics for the TIAGo image.

## Running

**Without the robot.** The dry run in `tiago_integration/README.md` replays a recorded scan through the full loop, with a fake navigation bridge:

```bash
python tiago_integration/run_dry_run.py -c configs/test/test_tiago_room_config.json \
  --scan_log <scan_log.json> --output_dir output_dry_run/ --n_poses 5
```

**With the robot.** Connect to its network, calibrate the bridge, go through `README_run_magician_tiago.md` (room measurements, camera height, start position), then launch `tiago_integration/run_real.py`.

Runs are interactive by default: before each move, the operator sees the pose chosen by the planner and confirms it, skips it, or sends a manual goal. This was our safety check with a real robot in a room. `--no_interactive` turns it off. The run logs in `runs/` show these prompts.

## Post-processing

The scripts in `tools/` work on the output folder of a run (`scan_log.json` plus the captured frames):

- `refusion_hires.py`: TSDF fusion again, with the band mask (`--mask-rows 0 128`) and a depth cap (`--dmax`).
- `make_mesh_from_scan.py`: Poisson mesh from a fused cloud.
- `view_scan_frames.py`: frame-by-frame RGB-D viewer, used to annotate the band.
- `build_viewer.py`, `generate_video_build.py`, `visualize_run.py`: viewers and videos of a run.
- `p01_run_mast3r.py`, `p01_dense_ply.py`: poses and dense cloud from MASt3R.
- `mapanything_server.py`, `p02_*.py`, `p03_*.py`: MapAnything experiments.
- `test_unidepth.py`: UniDepth v2 test.

## Runs

| Date | Folder | What |
|---|---|---|
| 13 May 2026 | `runs/output_scan/13_05*`, `runs/output_raw`, `runs/output_cicp`, `runs/output_noicp` | Manual scans, first TSDF fusions, ICP tests |
| 19 May 2026 | `runs/output_scan/19_05*`, `runs/output_real/19_05_19h27` | First runs of the loop on the robot, room V002 |
| 20 May 2026 | `runs/output_real/20_05_18h33`, `runs/Results_frames_magician/20/05_18h33` | Reference run: 64 minutes, 86 viewpoints |
| 3 June 2026 | `runs/Results_frames_magician/03/` | Five shorter runs in a second room |

Each run folder keeps its `scan_log.json` (one entry per captured view, with pose and time), `decisions_log.json` (the candidates of the beam search at each step, when recorded), `real_run_summary.json` and the terminal log. The RGB-D frames, point clouds, meshes and saved Gaussians (about 2.5 GB) are not in this repository.
