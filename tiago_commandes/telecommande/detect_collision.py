import sys
import os

def detect_collision(client):
    """
    Returns a tuple of minimum distances: (front_laser, rear_laser, head_depth) in meters.
    Includes filtering to reduce noise sensitivity and focus on relevant areas.
    """
    remote_code = """
import rospy
import numpy as np
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge

rospy.init_node('ssh_collision_detector_temp', anonymous=True, disable_signals=True)

def get_laser_min(topic, angle_range_deg=60):
    try:
        msg = rospy.wait_for_message(topic, LaserScan, timeout=1.0)
        ranges = np.array(msg.ranges)
        
        # Filter by angle (focus on front/back arc)
        num_points = len(ranges)
        mid = num_points // 2
        # Assuming 0 is the center of the scan for front_raw and rear_raw
        half_width = int((angle_range_deg / 360.0) * num_points)
        roi_ranges = ranges[mid - half_width : mid + half_width]
        
        valid = roi_ranges[np.isfinite(roi_ranges)]
        valid = valid[(valid > msg.range_min) & (valid < msg.range_max)]
        
        # Use 1st percentile to be robust to single-point noise
        if len(valid) > 10:
            return float(np.percentile(valid, 1))
        elif len(valid) > 0:
            return float(np.min(valid))
        return 999.0
    except:
        return 999.0

def get_depth_min(topic, threshold_m=0.8):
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
            
        h, w = depth_img.shape
        # ROI: Central 60% horizontally, avoid top 20% (ceiling) and bottom 20% (floor near base)
        roi = depth_img[int(h*0.2):int(h*0.8), int(w*0.2):int(w*0.8)]
        
        valid = roi[np.isfinite(roi)]
        valid = valid[valid > 0.1] # Ignore very near noise/lens issues
        
        if len(valid) > 100: # Need at least 100 points to consider it an obstacle
            return float(np.percentile(valid, 1))
        elif len(valid) > 0:
            return float(np.min(valid))
        return 999.0
    except:
        return 999.0

f = get_laser_min('/scan_raw')
r = get_laser_min('/scan_rear_raw')
h = get_depth_min('/xtion/depth_registered/image_raw')
print(f"{f},{r},{h}")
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
        print(f"Front Laser Min (Filtered): {front:.3f} m")
        print(f"Rear Laser Min (Filtered) : {rear:.3f} m")
        print(f"Head Depth Min (ROI)      : {head:.3f} m")
    finally:
        client.disconnect()
