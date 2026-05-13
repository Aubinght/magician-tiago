import sys
import os

def goto_safe(client, x, y, theta_rad=0.0, safe_dist=0.15):
    """
    Navigates to (x, y, theta) while continuously monitoring lasers and depth camera.
    Cancels the goal if any obstacle gets closer than safe_dist.
    Forcefully stops the base and performs a small "back off" movement to clear the obstacle.
    """
    import math
    q_z = math.sin(theta_rad / 2.0)
    q_w = math.cos(theta_rad / 2.0)

    remote_code = f"""
import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Twist
from rosgraph_msgs.msg import Log
import numpy as np
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge

rospy.init_node('ssh_goto_safe_node', anonymous=True, disable_signals=True)

ros_logs = []
def _rosout_cb(msg):
    if msg.level >= 4:
        lvl = {{4:'WARN', 8:'ERROR', 16:'FATAL'}}.get(msg.level, str(msg.level))
        ros_logs.append(f"ROSLOG:{{lvl}}:[{{msg.name}}] {{msg.msg}}")
rospy.Subscriber('/rosout_agg', Log, _rosout_cb)

# Snapshot de la position courante dans le fichier log ROS
import glob as _glob
_log_offset = 0
_log_path = None
_candidates = _glob.glob(os.path.expanduser('~/.ros/log/latest/rosout.log'))
if _candidates:
    _log_path = _candidates[0]
    try:
        _log_offset = os.path.getsize(_log_path)
    except OSError:
        pass

# Zero-velocity publisher for emergency stops
cmd_pub = rospy.Publisher('/mobile_base_controller/cmd_vel', Twist, queue_size=1)

min_dist_front = 999.0
min_dist_rear = 999.0
min_dist_head = 999.0

def filter_laser(msg, angle_range_deg=60):
    ranges = np.array(msg.ranges)
    num_points = len(ranges)
    mid = num_points // 2
    half_width = int((angle_range_deg / 360.0) * num_points)
    roi_ranges = ranges[mid - half_width : mid + half_width]
    valid = roi_ranges[np.isfinite(roi_ranges)]
    valid = valid[(valid > msg.range_min) & (valid < msg.range_max)]
    if len(valid) > 10:
        return float(np.percentile(valid, 1))
    return 999.0

def front_cb(msg):
    global min_dist_front
    min_dist_front = filter_laser(msg)

def rear_cb(msg):
    global min_dist_rear
    min_dist_rear = filter_laser(msg)

bridge = CvBridge()
def head_cb(msg):
    global min_dist_head
    try:
        if msg.encoding in ['32FC1', '16UC1']:
            depth_img = bridge.imgmsg_to_cv2(msg, msg.encoding)
            if msg.encoding == '16UC1':
                depth_img = depth_img.astype(np.float32) / 1000.0
            
            h, w = depth_img.shape
            roi = depth_img[int(h*0.2):int(h*0.8), int(w*0.2):int(w*0.8)]
            valid = roi[np.isfinite(roi)]
            valid = valid[valid > 0.1]
            if len(valid) > 100:
                min_dist_head = float(np.percentile(valid, 1))
            else:
                min_dist_head = 999.0
    except:
        pass

rospy.Subscriber('/scan_raw', LaserScan, front_cb)
rospy.Subscriber('/scan_rear_raw', LaserScan, rear_cb)
rospy.Subscriber('/xtion/depth_registered/image_raw', Image, head_cb)

ac = actionlib.SimpleActionClient("move_base", MoveBaseAction)
ac.wait_for_server()

goal = MoveBaseGoal()
goal.target_pose.header.frame_id = "map"
goal.target_pose.header.stamp = rospy.Time.now()
goal.target_pose.pose.position.x = {x}
goal.target_pose.pose.position.y = {y}
goal.target_pose.pose.orientation.z = {q_z}
goal.target_pose.pose.orientation.w = {q_w}

def _dump_file_logs():
    if _log_path is None:
        return
    try:
        with open(_log_path, 'rb') as _f:
            _f.seek(_log_offset)
            _new = _f.read().decode('utf-8', errors='replace')
        for _line in _new.splitlines():
            _l = _line.strip()
            if _l and any(k in _l for k in ('WARN', 'ERROR', 'FATAL')):
                print(f"FILELOG:{{_l}}")
    except Exception as _e:
        print(f"FILELOG_ERR:{{_e}}")

ac.send_goal(goal)
rate = rospy.Rate(20) # 20Hz for faster reaction
aborted = False

while not rospy.is_shutdown():
    state = ac.get_state()
    if state in [actionlib.GoalStatus.SUCCEEDED, actionlib.GoalStatus.ABORTED, actionlib.GoalStatus.PREEMPTED]:
        break
        
    # Check for collisions
    # Identify which sensor is closest
    dists = [('front', min_dist_front), ('rear', min_dist_rear), ('head', min_dist_head)]
    closest_sensor, current_min = min(dists, key=lambda x: x[1])

    if current_min < {safe_dist}:
        # 1. Immediate stop
        ac.cancel_goal()
        stop_msg = Twist()
        for _ in range(5):
            cmd_pub.publish(stop_msg)
            rospy.sleep(0.01)
            
        # 2. Back off movement (approx 5-10cm)
        # If obstacle is in front (front/head), move backward (vx < 0)
        # If obstacle is in rear, move forward (vx > 0)
        backoff_msg = Twist()
        if closest_sensor in ['front', 'head']:
            backoff_msg.linear.x = -0.1 # m/s
            direction = "arriere"
        else:
            backoff_msg.linear.x = 0.1 # m/s
            direction = "avant"
            
        for _ in range(16):
            cmd_pub.publish(backoff_msg)
            rospy.sleep(0.05)
        cmd_pub.publish(stop_msg)

        for _log in ros_logs:
            print(_log)
        _dump_file_logs()
        print(f"NAVIGATE_RESULT:STOPPED_BY_OBSTACLE:{{closest_sensor}}:{{current_min:.2f}}m. Recul de securite vers l'{{direction}}...")
        aborted = True
        break
    rate.sleep()

if not aborted:
    state = ac.get_state()
    status_text = ac.get_goal_status_text()
    for _log in ros_logs:
        print(_log)
    _dump_file_logs()
    if state == actionlib.GoalStatus.SUCCEEDED:
        print("NAVIGATE_RESULT:SUCCESS")
    else:
        print(f"NAVIGATE_RESULT:FAILED:{{state}}:{{status_text}}")
"""
    remote_tmp_path = "/tmp/tiago_goto_safe.py"
    try:
        with client.sftp.file(remote_tmp_path, 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command(f"python3 {remote_tmp_path}")
        return out
    except Exception as e:
        print(f"Failed to goto_safe: {e}")
