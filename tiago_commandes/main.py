from tiago_controller.client import TiagoClient
from tiago_controller.exploration.movement import MovementController
from tiago_controller.perception.camera import CameraInterface
from tiago_controller.perception.capture_pose import capture_rgbd_with_pose
from tiago_controller.perception.perception import SceneReconstructor
from tiago_controller.exploration.exploration import ExplorationManager
from magician_bridge import MagicianTiagoBridge, run_magician_bridge_demo
import getpass
import subprocess

def main():
    # Load password from file if it exists (dev convenience)
    password = None
    try:
        with open("password.txt", "r") as f:
            password = f.read().strip()
    except FileNotFoundError:
        pass
        
    HOSTNAME = '10.68.0.1'
    USERNAME = 'pal'
    
    if not password:
        password = getpass.getpass(prompt=f"Password for {USERNAME}@{HOSTNAME}: ")
        
    client = TiagoClient(hostname=HOSTNAME, username=USERNAME, password=password)
    
    if client.connect():
        # Initialize modules
        move_ctrl = MovementController(client)
        cam_ctrl = CameraInterface(client)
        perceiver = SceneReconstructor()
        explorer = ExplorationManager(move_ctrl, cam_ctrl, perceiver)
        
        try:
            while True:
                cmd = input("Tiago> ").strip()
                parts = cmd.split()
                if not parts: continue
                
                action = parts[0]
                
                if action == 'exit':
                    break
                elif action == 'explore':
                    steps = int(parts[1]) if len(parts) > 1 else 3
                    explorer.run_routine(steps)
                elif action == 'snap':
                    cam_ctrl.capture_image("snapshot.jpg")
                elif action == 'snap_rgbd':
                    cam_ctrl.capture_rgbd("snapshot")
                elif action == 'snap_rgbd_pose':
                    # Capture rgbd and pose together (best-effort sync)
                    pose_info = capture_rgbd_with_pose(cam_ctrl, parent='map', child='xtion_depth_optical_frame')
                    if pose_info:
                        print(pose_info)
                    else:
                        print('Capture failed')
                elif action == 'forward':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0 
                    move_ctrl.forward(duration=dist)
                elif action == 'back':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0
                    move_ctrl.backward(duration=dist)
                elif action == 'turn':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0
                    move_ctrl.turn(duration=dist)
                elif action == 'gps':
                    remote_code = """
import rospy; import sys
rospy.init_node('ssh_gps_reader', anonymous=True, disable_signals=True)
try:
    from sensor_msgs.msg import NavSatFix
    msg = rospy.wait_for_message('/gps/fix', NavSatFix, timeout=2.0)
    print(f"GPS Fix -> Latitude: {msg.latitude}, Longitude: {msg.longitude}")
except Exception:
    try:
        from nav_msgs.msg import Odometry
        msg = rospy.wait_for_message('/direct_laser_odometry/odom', Odometry, timeout=2.0)
        print(f"Laser Odom -> X: {msg.pose.pose.position.x}, Y: {msg.pose.pose.position.y}")
    except Exception as e:
        print("Odom indisponible:", e)
"""
                    with client.sftp.file("/tmp/get_gps.py", 'w') as f:
                        f.write(remote_code)
                    out, err = client.execute_command("python3 /tmp/get_gps.py")
                    print(out.strip() if out else err.strip())
                elif action == 'rosenv':
                    remote_code = """
echo "ROS_DISTRO=$ROS_DISTRO"
echo "--- /opt/ros ---"
ls /opt/ros 2>/dev/null || true
echo "--- which python3 ---"
which python3 || true
echo "--- rclpy ---"
python3 -c "import rclpy; print(rclpy.__file__)" 2>&1 || true
"""
                    out, err = client.execute_command(remote_code)
                    if out:
                        print(out.strip())
                    if err:
                        print(err.strip())
                elif action == 'tf_list':
                    remote_code = """
import rospy
import tf2_ros

rospy.init_node('ssh_tf_list', anonymous=True, disable_signals=True)
tf_buffer = tf2_ros.Buffer()
tf_listener = tf2_ros.TransformListener(tf_buffer)

rospy.sleep(1.0)
frames = tf_buffer.all_frames_as_string()
print(frames if frames else 'No TF frames received')
"""
                    with client.sftp.file("/tmp/tf_list.py", 'w') as f:
                        f.write(remote_code)
                    out, err = client.execute_command("python3 /tmp/tf_list.py")
                    print(out.strip() if out else err.strip())
                elif action == 'laser':
                    subprocess.run(["python3", "telecommande/recuperer_laser.py"])
                elif action == 'goto':
                    if len(parts) >= 3:
                        args = ["python3", "telecommande/aller_a.py", parts[1], parts[2]]
                        if len(parts) > 3:
                            args.append(parts[3])
                        subprocess.run(args)
                    else:
                        print("Usage: goto <X> <Y> [Theta]")
                elif action == 'goto_odom':
                    if len(parts) >= 3:
                        args = ["python3", "telecommande/aller_a_odom.py", parts[1], parts[2]]
                        if len(parts) > 3:
                            args.append(parts[3])
                        subprocess.run(args)
                    else:
                        print("Usage: goto_odom <X> <Y> [Theta]")
                elif action == 'set_pose':
                    if len(parts) >= 3:
                        x = float(parts[1])
                        y = float(parts[2])
                        theta = float(parts[3]) if len(parts) > 3 else 0.0
                        move_ctrl.set_pose(x, y, theta)
                    else:
                        print("Usage: set_pose <X> <Y> [Theta]")
                elif action == 'collision':
                    front, rear, head = move_ctrl.detect_collision()
                    print(f"Front Laser Min : {front:.3f} m")
                    print(f"Rear Laser Min  : {rear:.3f} m")
                    print(f"Head Depth Min  : {head:.3f} m")
                elif action == 'goto_safe':
                    if len(parts) >= 3:
                        x = float(parts[1])
                        y = float(parts[2])
                        theta_deg = float(parts[3]) if len(parts) > 3 else 0.0
                        import math
                        theta_rad = math.radians(theta_deg)
                        res = move_ctrl.goto_safe(x, y, theta_rad, safe_dist=0.6)
                        if res: print(res.strip())
                    else:
                        print("Usage: goto_safe <X> <Y> [Theta]")
                elif action == 'm2_demo':
                    run_magician_bridge_demo(client)
                elif action == 'm2_goto':
                    if len(parts) >= 6:
                        pose = tuple(float(p) for p in parts[1:6])
                        bridge = MagicianTiagoBridge(client)
                        bridge.execute_goal(pose)
                    else:
                        print("Usage: m2_goto <X> <Y> <Z> <elev_deg> <azim_deg>  (unités MAGICIAN internes)")
                elif action == 'caminfo':
                    topic = parts[1] if len(parts) > 1 else "/xtion/rgb/camera_info"
                    print(f"Fetching CameraInfo from {topic}...")
                    print(cam_ctrl.get_camera_info(topic=topic))
                else:
                    print("Commands: explore [steps], snap, snap_rgbd, gps, laser, collision, caminfo [topic]")
                    print("          goto <x><y>[t], goto_safe <x><y>[t], goto_odom <x><y>[t], set_pose <x><y>[t]")
                    print("          forward [s], back [s], turn [s]")
                    print("          m2_demo                              — affiche la conversion Maillon 2")
                    print("          m2_goto <X> <Y> <Z> <elev> <azim>   — exécute un goal MAGICIAN sur TIAGo")
                    print("          exit")
        finally:
            client.disconnect()

if __name__ == "__main__":
    main()

