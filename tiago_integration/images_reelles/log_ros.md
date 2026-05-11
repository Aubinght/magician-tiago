python "~/TIAGo/main.py"
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
^CTraceback (most recent call last):
  File "~/TIAGo/main.py", line 111, in <module>
    main()
  File "~/TIAGo/main.py", line 26, in main
    if client.connect():
       ^^^^^^^^^^^^^^^^
  File "~/TIAGo/tiago_controller/client.py", line 18, in connect
    self.client.connect(self.hostname, username=self.username, password=self.password, timeout=10)
  File "~/miniforge3/lib/python3.12/site-packages/paramiko/client.py", line 384, in connect
    sock.connect(addr)
KeyboardInterrupt
 conda activate base

(base) user@laptop TIAGo %  conda act
ivate base
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> o
Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd
Capturing RGBD...
Executing: python /tmp/tiago_capture_rgbd.py
Downloading to captured_data/snapshot_20260506_174719_rgb.jpg and captured_data/snapshot_20260506_174719_depth.png...
Tiago> snap_rgbd
Capturing RGBD...
Executing: python /tmp/tiago_capture_rgbd.py
Downloading to captured_data/snapshot_20260506_174742_rgb.jpg and captured_data/snapshot_20260506_174742_depth.png...
Tiago> turn 45   
Executing: python3 /tmp/tiago_move_cmd.py
turn 0   
Move Error: bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Tiago> Executing: python3 /tmp/tiago_move_cmd.py
Move Error: bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Tiago> turn 0
Executing: python3 /tmp/tiago_move_cmd.py
Move Error: bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Tiago> turn 0.1
Executing: python3 /tmp/tiago_move_cmd.py
Move Error: bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Tiago> turn 3.14
Executing: python3 /tmp/tiago_move_cmd.py
Move Error: bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Tiago> turn 6.28
Executing: python3 /tmp/tiago_move_cmd.py
Move Error: bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Tiago> o
Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd
Capturing RGBD...
Executing: python /tmp/tiago_capture_rgbd.py
Downloading to captured_data/snapshot_20260506_175245_rgb.jpg and captured_data/snapshot_20260506_175245_depth.png...
Tiago> snap_rgbd
Capturing RGBD...
Executing: python /tmp/tiago_capture_rgbd.py
Downloading to captured_data/snapshot_20260506_175250_rgb.jpg and captured_data/snapshot_20260506_175250_depth.png...
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 111, in <module>
    main()
  File "~/TIAGo/main.py", line 35, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % pytho
n "~/TIAGo/test.py"
Traceback (most recent call last):
  File "~/TIAGo/test.py", line 1, in <module>
    import rospy
ModuleNotFoundError: No module named 'rospy'
(base) user@laptop TIAGo % pytho
n "~/TIAGo/test.py"
Traceback (most recent call last):
  File "~/TIAGo/test.py", line 1, in <module>
    import rospy
ModuleNotFoundError: No module named 'rospy'
(base) user@laptop TIA
(base) user@laptop TIA
(base) user@laptop TIA
(base) user@laptop TIAGo % 
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 4, in <module>
    from tiago_controller.perception.capture_pose import capture_rgbd_with_pose
  File "~/TIAGo/tiago_controller/perception/capture_pose.py", line 2, in <module>
    import rospy
ModuleNotFoundError: No module named 'rospy'
(base) user@laptop TIAGo % ssh pal@10.68.0.1
source /opt/ros/noetic/setup.bash
python3 /home/pal/path/to/main.py
ssh: connect to host 10.68.0.1 port 22: Interrupted system call
source: no such file or directory: /opt/ros/noetic/setup.bash
python3: can't open file '/home/pal/path/to/main.py': [Errno 2] No such file or directory
(base) user@laptop TIAGo % ssh pal@10.68.0.1
source /opt/ros/noetic/setup.bash
python3 /home/pal/path/to/main.py
ssh: connect to host 10.68.0.1 port 22: Network is unreachable
source: no such file or directory: /opt/ros/noetic/setup.bash
python3: can't open file '/home/pal/path/to/main.py': [Errno 2] No such file or directory
(base) user@laptop TIAGo % ssh pal@10.68.0.1
source /opt/ros/noetic/setup.bash
python3 /home/pal/path/to/main.py
The authenticity of host '10.68.0.1 (10.68.0.1)' can't be established.
ED25519 key fingerprint is: SHA256:J4ZlnfWPMxkP99fJt1AOaMaYO5EVFBW/VXGKsEnnFLw
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])? ^C
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 4, in <module>
    from tiago_controller.perception.capture_pose import capture_rgbd_with_pose
  File "~/TIAGo/tiago_controller/perception/capture_pose.py", line 2, in <module>
    import rospy
ModuleNotFoundError: No module named 'rospy'
(base) user@laptop TIAGo % ssh pal@10.68.0.1
source /opt/ros/noetic/setup.bash
python3 /home/pal/path/to/main.py
The authenticity of host '10.68.0.1 (10.68.0.1)' can't be established.
ED25519 key fingerprint is: SHA256:J4ZlnfWPMxkP99fJt1AOaMaYO5EVFBW/VXGKsEnnFLw
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fin^C
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
^CTraceback (most recent call last):
  File "~/TIAGo/main.py", line 119, in <module>
    main()
  File "~/TIAGo/main.py", line 27, in main
    if client.connect():
       ^^^^^^^^^^^^^^^^
  File "~/TIAGo/tiago_controller/client.py", line 18, in connect
    self.client.connect(self.hostname, username=self.username, password=self.password, timeout=10)
  File "~/miniforge3/lib/python3.12/site-packages/paramiko/client.py", line 384, in connect
    sock.connect(addr)
KeyboardInterrupt

(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> o
Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
Executing: test -f /tmp/tiago_capture_rgb.jpg && echo ok
bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Traceback (most recent call last):
  File "/tmp/tiago_capture_rgbd_pose.py", line 8, in <module>
    import rclpy
ModuleNotFoundError: No module named 'rclpy'
{'translation': (0.0, 0.0, 0.0), 'quaternion': (0.0, 0.0, 0.0, 1.0), 'rgb_path': 'captured_data/snapshot_20260506_183659_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_183659_depth.png'}
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
Executing: test -f /tmp/tiago_capture_rgb.jpg && echo ok
bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Traceback (most recent call last):
  File "/tmp/tiago_capture_rgbd_pose.py", line 8, in <module>
    import rclpy
ModuleNotFoundError: No module named 'rclpy'
{'translation': (0.0, 0.0, 0.0), 'quaternion': (0.0, 0.0, 0.0, 1.0), 'rgb_path': 'captured_data/snapshot_20260506_183709_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_183709_depth.png'}
Tiago> echo $ROS_DISTRO
ls /opt/ros
which python3
python3 -c "import rclpy; print(rclpy.__file__)"Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> 
Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> echo $ROS_DISTRO
ls /opt/ros
which python3
python3 -c "import rclpy; print(rclpy.__file__)"Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> echo $ROS_DISTRO
ls /opt/ros
which python3
python3 -c "import rclpy; print(rclpy.__file__)"Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> exit
Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 119, in <module>
    main()
  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % echo $ROS_DISTRO
ls /opt/ros
which python3
python3 -c "import rclpy; print(rclpy.__file__)"

ls: /opt/ros: No such file or directory
python3
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'rclpy'
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> echo $ROS_DISTRO
ls /opt/ros
which python3
python3 -c "import rclpy; print(rclpy.__file__)"Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> rosenv
Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> rosenv
Commands: explore [steps], snap, snap_rgbd, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd
Camera error: Socket is closed
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 119, in <module>
    print("Usage: goto_odom <X> <Y> [Theta]")

  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> rosenbv
Commands: explore [steps], snap, snap_rgbd, snap_rgbd_pose, rosenv, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> rosenv
Executing: 
echo "ROS_DISTRO=$ROS_DISTRO"
echo "--- /opt/ros ---"
ls /opt/ros 2>/dev/null || true
echo "--- which python3 ---"
which python3 || true
echo "--- rclpy ---"
python3 -c "import rclpy; print(rclpy.__file__)" 2>&1 || true

ROS_DISTRO=noetic
--- /opt/ros ---
noetic
--- which python3 ---
/usr/bin/python3
--- rclpy ---
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'rclpy'
bash: /opt/ros/humble/setup.bash: No such file or directory
bash: /opt/ros/foxy/setup.bash: No such file or directory
bash: /opt/ros/galactic/setup.bash: No such file or directory
Tiago> snap_rgb
Commands: explore [steps], snap, snap_rgbd, snap_rgbd_pose, rosenv, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd
Capturing RGBD...
Executing: python /tmp/tiago_capture_rgbd.py
Downloading to captured_data/snapshot_20260506_184157_rgb.jpg and captured_data/snapshot_20260506_184157_depth.png...
Tiago> snap_rgbd
Capturing RGBD...
Executing: python /tmp/tiago_capture_rgbd.py
Downloading to captured_data/snapshot_20260506_184202_rgb.jpg and captured_data/snapshot_20260506_184202_depth.png...
Tiago> va^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 134, in <module>
    main()
  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> o
Commands: explore [steps], snap, snap_rgbd, snap_rgbd_pose, rosenv, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.0, 0.0, 0.0], 'quaternion': [0.0, 0.0, 0.0, 1.0], 'rgb_path': 'captured_data/snapshot_20260506_184412_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_184412_depth.png'}
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.0, 0.0, 0.0], 'quaternion': [0.0, 0.0, 0.0, 1.0], 'rgb_path': 'captured_data/snapshot_20260506_184428_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_184428_depth.png'}
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.0, 0.0, 0.0], 'quaternion': [0.0, 0.0, 0.0, 1.0], 'rgb_path': 'captured_data/snapshot_20260506_184451_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_184451_depth.png'}
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 134, in <module>
    main()
  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> o
Commands: explore [steps], snap, snap_rgbd, snap_rgbd_pose, rosenv, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.0, 0.0, 0.0], 'quaternion': [0.0, 0.0, 0.0, 1.0], 'rgb_path': 'captured_data/snapshot_20260506_184712_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_184712_depth.png'}
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 134, in <module>
    main()
  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.0, 0.0, 0.0], 'quaternion': [0.0, 0.0, 0.0, 1.0], 'rgb_path': 'captured_data/snapshot_20260506_184733_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_184733_depth.png'}
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 134, in <module>
    subprocess.run(args)

  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

python "~/TIAGo/main.py"
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno 51] Network is unreachable
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> o
Commands: explore [steps], snap, snap_rgbd, snap_rgbd_pose, rosenv, tf_list, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> tf_list
Executing: python3 /tmp/tf_list.py
Frame base_antenna_left_link exists with parent base_link.
Frame base_link exists with parent base_footprint.
Frame base_antenna_right_link exists with parent base_link.
Frame base_dock_link exists with parent base_link.
Frame base_footprint exists with parent odom.
Frame base_front_laser_link exists with parent base_link.
Frame base_imu_link exists with parent base_link.
Frame base_rear_laser_link exists with parent base_link.
Frame rgbd_laser_link exists with parent base_footprint.
Frame suspension_front_left_link exists with parent base_link.
Frame suspension_front_right_link exists with parent base_link.
Frame suspension_rear_left_link exists with parent base_link.
Frame suspension_rear_right_link exists with parent base_link.
Frame torso_fixed_column_link exists with parent base_link.
Frame torso_fixed_link exists with parent base_link.
Frame virtual_base_laser_link exists with parent base_link.
Frame xtion_depth_frame exists with parent xtion_rgb_frame.
Frame xtion_rgb_frame exists with parent xtion_orbbec_aux_joint_frame.
Frame xtion_depth_optical_frame exists with parent xtion_depth_frame.
Frame xtion_link exists with parent head_2_link.
Frame head_2_link exists with parent head_1_link.
Frame xtion_optical_frame exists with parent xtion_link.
Frame xtion_orbbec_aux_joint_frame exists with parent xtion_link.
Frame xtion_rgb_optical_frame exists with parent xtion_rgb_frame.
Frame odom exists with parent map.
Frame head_1_link exists with parent torso_lift_link.
Frame torso_lift_link exists with parent torso_fixed_link.
Frame wheel_front_left_link exists with parent suspension_front_left_link.
Frame wheel_front_right_link exists with parent suspension_front_right_link.
Frame wheel_rear_left_link exists with parent suspension_rear_left_link.
Frame wheel_rear_right_link exists with parent suspension_rear_right_link.
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 151, in <module>
    main()
  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Failed to connect: [Errno None] Unable to connect to port 22 on 10.68.0.1
(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> o
Commands: explore [steps], snap, snap_rgbd, snap_rgbd_pose, rosenv, tf_list, gps, laser, goto <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t], forward [s], back [s], turn [s], exit
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.4497369629666008, -0.08212117726712431, 1.3924087400122278], 'quaternion': [-0.2699594265975669, 0.6638308377247097, -0.6471206950910671, 0.26016404990251285], 'rgb_path': 'captured_data/snapshot_20260506_184954_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_184954_depth.png'}
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.44870184004786173, -0.03422518786968126, 1.3924087400122278], 'quaternion': [-0.39626143182467477, 0.5970982756393086, -0.5826629455115766, 0.38334634314754656], 'rgb_path': 'captured_data/snapshot_20260506_185003_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_185003_depth.png'}
Tiago> ^CDisconnected.
Traceback (most recent call last):
  File "~/TIAGo/main.py", line 151, in <module>
    main()
  File "~/TIAGo/main.py", line 36, in main
    cmd = input("Tiago> ").strip()
          ^^^^^^^^^^^^^^^^
KeyboardInterrupt

(base) user@laptop TIAGo % python "~/TIAGo/main.py"
Connecting to 10.68.0.1...
Connected successfully.
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.12459857585035627, 0.6924600444485856, 1.3931315523950492], 'quaternion': [0.625255909287286, -0.3446253862790203, 0.340339342222576, -0.6119293449156276], 'rgb_path': 'captured_data/snapshot_20260506_185440_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_185440_depth.png'}
Tiago> snap_rgbd_pose
Executing: python3 /tmp/tiago_capture_rgbd_pose.py
{'translation': [0.07769862243533687, 0.7012158500071692, 1.3931315523950492], 'quaternion': [0.6811874836124987, -0.21376440568136365, 0.21220672547186192, -0.6672755777771839], 'rgb_path': 'captured_data/snapshot_20260506_185452_rgb.jpg', 'depth_path': 'captured_data/snapshot_20260506_185452_depth.png'}
Tiago> 