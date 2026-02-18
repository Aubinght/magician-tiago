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
