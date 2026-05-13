import sys
import os

def goto_safe(client, x, y, theta_rad=0.0, safe_dist=0.3):
    """
    Navigates to (x, y, theta) while continuously monitoring lasers and depth camera.
    Cancels the goal if any obstacle gets closer than safe_dist.
    """
    import math
    q_z = math.sin(theta_rad / 2.0)
    q_w = math.cos(theta_rad / 2.0)

    remote_code = f"""
import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
import numpy as np
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge

rospy.init_node('ssh_goto_safe_node', anonymous=True, disable_signals=True)

min_dist_front = 999.0
min_dist_rear = 999.0
min_dist_head = 999.0

def front_cb(msg):
    global min_dist_front
    try:
        ranges = np.array(msg.ranges)
        valid = ranges[np.isfinite(ranges)]
        valid = valid[(valid > msg.range_min) & (valid < msg.range_max)]
        if len(valid) > 0:
            min_dist_front = float(np.min(valid))
    except:
        pass

def rear_cb(msg):
    global min_dist_rear
    try:
        ranges = np.array(msg.ranges)
        valid = ranges[np.isfinite(ranges)]
        valid = valid[(valid > msg.range_min) & (valid < msg.range_max)]
        if len(valid) > 0:
            min_dist_rear = float(np.min(valid))
    except:
        pass

bridge = CvBridge()
def head_cb(msg):
    global min_dist_head
    try:
        if msg.encoding == '32FC1':
            depth_img = bridge.imgmsg_to_cv2(msg, "32FC1")
        elif msg.encoding == '16UC1':
            depth_img = bridge.imgmsg_to_cv2(msg, "16UC1")
            depth_img = depth_img.astype(np.float32) / 1000.0
        else:
            return
        valid = depth_img[np.isfinite(depth_img)]
        valid = valid[valid > 0.0]
        if len(valid) > 0:
            min_dist_head = float(np.min(valid))
    except:
        pass

rospy.Subscriber('/scan_raw', LaserScan, front_cb)
rospy.Subscriber('/scan_rear_raw', LaserScan, rear_cb)
rospy.Subscriber('/xtion/depth_registered/image_raw', Image, head_cb)

ac = actionlib.SimpleActionClient("move_base", MoveBaseAction)
print("Attente du serveur de navigation (move_base)...")
ac.wait_for_server()

goal = MoveBaseGoal()
goal.target_pose.header.frame_id = "map"
goal.target_pose.header.stamp = rospy.Time.now()

goal.target_pose.pose.position.x = {x}
goal.target_pose.pose.position.y = {y}
goal.target_pose.pose.orientation.z = {q_z}
goal.target_pose.pose.orientation.w = {q_w}

print(f"Objectif envoye: X={{goal.target_pose.pose.position.x}}, Y={{goal.target_pose.pose.position.y}}. Attente d'arrivee (safe_dist={safe_dist}m)...")
ac.send_goal(goal)

rate = rospy.Rate(10)
aborted = False

while not rospy.is_shutdown():
    state = ac.get_state()
    if state in [actionlib.GoalStatus.SUCCEEDED, actionlib.GoalStatus.ABORTED, actionlib.GoalStatus.PREEMPTED]:
        break
        
    current_min = min(min_dist_front, min_dist_rear, min_dist_head)
    if current_min < {safe_dist}:
        print(f"URGENCE! Obstacle detecte a {{current_min:.2f}}m. Annulation de l'objectif.")
        ac.cancel_goal()
        aborted = True
        break
        
    rate.sleep()

if not aborted:
    state = ac.get_state()
    if state == actionlib.GoalStatus.SUCCEEDED:
        print("Commande atteinte avec succes !")
    else:
        print(f"Deplacement termine (Status: {{state}}).")
"""
    remote_tmp_path = "/tmp/tiago_goto_safe.py"
    try:
        with client.sftp.file(remote_tmp_path, 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command(f"python3 {remote_tmp_path}")
        if err: print(f"Goto Safe Error: {err}")
        return out
    except Exception as e:
        print(f"Failed to goto_safe: {e}")

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        x = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
        y = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
        theta = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
        dist = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
        res = goto_safe(client, x, y, theta, dist)
        if res: print(res.strip())
    finally:
        client.disconnect()
