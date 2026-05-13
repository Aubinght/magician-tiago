import sys
import os

def detect_collision(client):
    """
    Returns a tuple of minimum distances: (front_laser, rear_laser, head_depth) in meters.
    Used to prevent collisions during exploration. Returns 999.0 if no obstacle or error.
    """
    remote_code = """
import rospy
import numpy as np
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge

rospy.init_node('ssh_collision_detector_temp', anonymous=True, disable_signals=True)

def get_laser_min(topic):
    try:
        msg = rospy.wait_for_message(topic, LaserScan, timeout=1.0)
        ranges = np.array(msg.ranges)
        valid = ranges[np.isfinite(ranges)]
        valid = valid[(valid > msg.range_min) & (valid < msg.range_max)]
        if len(valid) > 0:
            return float(np.min(valid))
        return 999.0
    except:
        return 999.0

def get_depth_min(topic):
    try:
        msg = rospy.wait_for_message(topic, Image, timeout=1.0)
        bridge = CvBridge()
        if msg.encoding == '32FC1':
            depth_img = bridge.imgmsg_to_cv2(msg, "32FC1")
        elif msg.encoding == '16UC1':
            depth_img = bridge.imgmsg_to_cv2(msg, "16UC1")
            depth_img = depth_img.astype(np.float32) / 1000.0
        else:
            return 999.0
            
        valid = depth_img[np.isfinite(depth_img)]
        valid = valid[valid > 0.0]
        if len(valid) > 0:
            return float(np.min(valid))
        return 999.0
    except:
        return 999.0

print(f"{get_laser_min('/scan_raw')},{get_laser_min('/scan_rear_raw')},{get_depth_min('/xtion/depth_registered/image_raw')}")
"""
    remote_tmp_path = "/tmp/tiago_detect_collision.py"
    try:
        with client.sftp.file(remote_tmp_path, 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command(f"python3 {remote_tmp_path}")
        if out:
            vals = out.strip().split(',')
            if len(vals) == 3:
                return float(vals[0]), float(vals[1]), float(vals[2])
        return 999.0, 999.0, 999.0
    except Exception as e:
        print(f"Collision detection error: {e}")
        return 999.0, 999.0, 999.0

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        front, rear, head = detect_collision(client)
        print(f"Front Laser Min : {front:.3f} m")
        print(f"Rear Laser Min  : {rear:.3f} m")
        print(f"Head Depth Min  : {head:.3f} m")
    finally:
        client.disconnect()
