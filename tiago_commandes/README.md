# TIAGo 3D Exploration Project

Control framework for the TIAGo robot to autonomously explore a room and reconstruct it in 3D.

## Approach
This project uses a **remote controller architecture**:
- The complex logic (Exploration strategy, 3D Reconstruction) runs on a powerful external computer (your laptop).
- The robot is controlled via **SSH** and **SFTP**.
- **Low-level actions** (Move, Capture Image) are sent as lightweight Python scripts executed directly on the robot's ROS environment.

This decouples the modern deep learning environment (Python 3.x, Pytorch) from the robot's potentially older ROS environment.

## Structure
The code is organized in the `tiago_controller` package:

```text
tiago_controller/
├── client.py               # Handles SSH connection and file transfer
├── exploration/            # Navigation and decision making
│   ├── movement.py         # Generates & executes ROS movement scripts
│   └── exploration.py      # Main loop: Move -> Stop -> Capture
└── perception/             # Vision and 3D processing
    ├── camera.py           # Captures images via ROS/OpenCV on robot
    └── perception.py       # (TODO) 3D Reconstruction algorithms
```

## Setup

1. **Requirements**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Configuration**:
   - Ensure you are connected to the robot's network.
   - The default IP is `10.68.0.1`.
   - Create a `password.txt` file (or enter password interactively).

## Usage

Run the interactive controller:
```bash
python3 main.py
```

### Commands
- `explore [N]`:  Launch an automated exploration sequence of N steps.
- `snap`:         Take a photo and save it locally.
- `snap_rgbd`:    Take RGB and Depth photos.
- `forward [s]`:  Move forward for s seconds.
- `turn [s]`:     Rotate for s seconds.
- `m2_demo`:      Show MAGICIAN→TIAGo conversion table (Maillon 2).
- `m2_goto X Y Z elev azim`: Execute a MAGICIAN goal on TIAGo.

## Calibration

The MAGICIAN–TIAGo bridge (`magician_bridge.py`) requires physical calibration of 5 constants
(camera height, camera offsets, axis convention, head tilt sign).

Run the interactive calibration wizard whenever TIAGo is accessible:

```bash
python3 tiago_commandes/calibration_wizard.py
python3 tiago_commandes/calibration_wizard.py --host 10.68.0.1 --password <robot-password>
```

The wizard connects to the robot via SSH, runs TF queries automatically, commands the head,
navigates 0.5 m, and patches `magician_bridge.py` with the measured values.

**Re-run calibration if:**
- Hardware configuration changed (head repositioned, URDF update)
- Working in a different room (axis convention may differ)
- Values in `magician_bridge.py` are suspect

**Last calibration:** 2026-05-13
| Constant | Value |
|---|---|
| AXIS_CONVENTION | 'ZX' (confirmed) |
| CAMERA_HEIGHT_M | 1.1929 m |
| CAMERA_OFFSET_X_M | 0.1852 m |
| CAMERA_OFFSET_Y_M | 0.1013 m |
| HEAD_TILT_SIGN | -1 |

After calibration, regenerate the MAGICIAN scene settings:
```bash
python3 tiago_integration/room_settings_generator.py
```
