import sys
import os

def goto_safe(client, x, y, theta_rad=0.0, safe_dist=0.15):
    """
    Navigates to (x, y, theta) while continuously monitoring lasers and depth camera.
    Cancels the goal if any obstacle gets closer than safe_dist.
    - Temporarily disables TIAGo's native safety for exclusive control.
    - Collects ROS logs for debugging.
    - Performs automatic back-off on collision.
    """
    import math
    q_z = math.sin(theta_rad / 2.0)
    q_w = math.cos(theta_rad / 2.0)

    remote_code = f"""
import os
import glob as _glob
import rospy
import actionlib
import subprocess
import numpy as np
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Twist
from rosgraph_msgs.msg import Log
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge

rospy.init_node('ssh_goto_safe_node', anonymous=True, disable_signals=True)

# --- LOGGING réseau (/rosout_agg) ---
ros_logs = []
def _rosout_cb(msg):
    if msg.level >= 4:
        lvl = {{4:'WARN', 8:'ERROR', 16:'FATAL'}}.get(msg.level, str(msg.level))
        ros_logs.append(f"ROSLOG:{{lvl}}:[{{msg.name}}] {{msg.msg}}")
rospy.Subscriber('/rosout_agg', Log, _rosout_cb)

# --- LOGGING fichier (~/.ros/log/latest/rosout.log) ---
_log_path = None
_log_offset = 0
_candidates = _glob.glob(os.path.expanduser('~/.ros/log/latest/rosout.log'))
if _candidates:
    _log_path = _candidates[0]
    try:
        _log_offset = os.path.getsize(_log_path)
    except OSError:
        pass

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

def _flush_logs():
    for _log in ros_logs:
        print(_log)
    _dump_file_logs()

# --- SAFETY TOGGLE ---
def set_pal_safety(enabled=True):
    cmd = "enable" if enabled else "disable"
    try:
        subprocess.run(["rosservice", "call", f"/pal_base_safety/{{cmd}}", "{{}}"], 
                       capture_output=True, timeout=2.0)
    except:
        pass

# --- COLLISION DETECTION ---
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
    except: pass

rospy.Subscriber('/scan_raw', LaserScan, front_cb)
rospy.Subscriber('/scan_rear_raw', LaserScan, rear_cb)
rospy.Subscriber('/xtion/depth_registered/image_raw', Image, head_cb)

# --- EXECUTION ---
cmd_pub = rospy.Publisher('/mobile_base_controller/cmd_vel', Twist, queue_size=1)
ac = actionlib.SimpleActionClient("move_base", MoveBaseAction)
ac.wait_for_server()

# Disable native safety for exclusive control
set_pal_safety(False)

try:
    goal = MoveBaseGoal()
    goal.target_pose.header.frame_id = "map"
    goal.target_pose.header.stamp = rospy.Time.now()
    goal.target_pose.pose.position.x = {x}
    goal.target_pose.pose.position.y = {y}
    goal.target_pose.pose.orientation.z = {q_z}
    goal.target_pose.pose.orientation.w = {q_w}

    # --- PRE-FLIGHT : vérifie que le planificateur global peut atteindre le goal ---
    try:
        import tf
        from nav_msgs.srv import GetPlan, GetPlanRequest
        from geometry_msgs.msg import PoseStamped
        _listener = tf.TransformListener()
        _listener.waitForTransform("map", "base_footprint", rospy.Time(0), rospy.Duration(2.0))
        (_trans, _rot) = _listener.lookupTransform("map", "base_footprint", rospy.Time(0))
        _start = PoseStamped()
        _start.header.frame_id = "map"
        _start.header.stamp = rospy.Time(0)
        _start.pose.position.x = _trans[0]
        _start.pose.position.y = _trans[1]
        _start.pose.orientation.w = 1.0
        _make_plan = rospy.ServiceProxy('/move_base/make_plan', GetPlan)
        _req = GetPlanRequest(start=_start, goal=goal.target_pose, tolerance=0.1)
        _resp = _make_plan(_req)
        if not _resp.plan.poses:
            _flush_logs()
            print("NAVIGATE_RESULT:PREFLIGHT_FAIL:no_global_plan")
            raise SystemExit(0)
        else:
            print(f"PREFLIGHT_OK:{{len(_resp.plan.poses)}}_waypoints")
    except SystemExit:
        raise
    except Exception as _pf_err:
        print(f"PREFLIGHT_SKIP:{{_pf_err}}")

    ac.send_goal(goal)
    rate = rospy.Rate(20)
    aborted = False

    while not rospy.is_shutdown():
        state = ac.get_state()
        if state in [actionlib.GoalStatus.SUCCEEDED, actionlib.GoalStatus.ABORTED, actionlib.GoalStatus.PREEMPTED]:
            break
            
        dists = [('front', min_dist_front), ('rear', min_dist_rear), ('head', min_dist_head)]
        closest_sensor, current_min = min(dists, key=lambda x: x[1])

        if current_min < {safe_dist}:
            ac.cancel_goal()
            stop_msg = Twist()
            for _ in range(5):
                cmd_pub.publish(stop_msg)
                rospy.sleep(0.01)
                
            backoff_msg = Twist()
            if closest_sensor in ['front', 'head']:
                backoff_msg.linear.x = -0.1
                direction = "arriere"
            else:
                backoff_msg.linear.x = 0.1
                direction = "avant"
                
            for _ in range(16):
                cmd_pub.publish(backoff_msg)
                rospy.sleep(0.05)
            cmd_pub.publish(stop_msg)
            _flush_logs()
            print(f"NAVIGATE_RESULT:STOPPED_BY_OBSTACLE:trigger={{closest_sensor}}:front={{min_dist_front:.3f}}:rear={{min_dist_rear:.3f}}:head={{min_dist_head:.3f}}:threshold={safe_dist:.3f}")
            aborted = True
            break
        rate.sleep()

    if not aborted:
        state = ac.get_state()
        status_text = ac.get_goal_status_text()
        _flush_logs()
        if state == actionlib.GoalStatus.SUCCEEDED:
            print("NAVIGATE_RESULT:SUCCESS")
        else:
            print(f"NAVIGATE_RESULT:FAILED:{{state}}:{{status_text}}")

finally:
    # Always re-enable native safety
    set_pal_safety(True)
"""
    remote_tmp_path = "/tmp/tiago_goto_safe.py"
    try:
        with client.sftp.file(remote_tmp_path, 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command(f"python3 {remote_tmp_path}")
        return out
    except Exception as e:
        print(f"Failed to goto_safe: {e}")
