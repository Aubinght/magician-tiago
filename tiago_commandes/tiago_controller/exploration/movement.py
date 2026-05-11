import time

class MovementController:
    def __init__(self, client):
        self.client = client
        # Default topic for TIAGo mobile base
        self.cmd_vel_topic = "/mobile_base_controller/cmd_vel"

    def move(self, linear_x, angular_z, duration=1.0):
        """
        Moves the robot by publishing to cmd_vel for a duration.
        """
        # Python script to run ON THE ROBOT
        remote_code = f"""
import rospy
from geometry_msgs.msg import Twist
import time

try:
    rospy.init_node('ssh_mover_temp', anonymous=True, disable_signals=True)
except Exception:
    pass # node likely already exists or issue

pub = rospy.Publisher('{self.cmd_vel_topic}', Twist, queue_size=1)
rate = rospy.Rate(10)
msg = Twist()
msg.linear.x = {linear_x}
msg.angular.z = {angular_z}

start_time = time.time()
while time.time() - start_time < {duration}:
    if rospy.is_shutdown(): break
    pub.publish(msg)
    rate.sleep()

# Stop
msg.linear.x = 0
msg.angular.z = 0
pub.publish(msg)
print("Finished move")
"""
        # We need to escape special chars if we passed it as a shell string, 
        # but since we file write it, it's safer.
        local_tmp_path = "/tmp/tiago_move_cmd.py"
        remote_tmp_path = "/tmp/tiago_move_cmd.py"
        
        # Write locally then upload? Or write directly?
        # Since we are running on local python, we can use sftp to write directly.
        try:
            with self.client.sftp.file(remote_tmp_path, 'w') as f:
                f.write(remote_code)
            
            # Execute remotely
            out, err = self.client.execute_command(f"python3 {remote_tmp_path}")
            if err: print(f"Move Error: {err}")
            return out
        except Exception as e:
            print(f"Failed to move: {e}")

    def forward(self, speed=0.1, duration=1.0):
        self.move(speed, 0, duration)

    def backward(self, speed=0.1, duration=1.0):
        self.move(-speed, 0, duration)

    def turn(self, speed=0.3, duration=1.0):
        self.move(0, speed, duration)

    def stop(self):
        self.move(0, 0, 0)

    def set_pose(self, x, y, theta=0.0):
        """
        Updates the robot's estimated pose in the map by publishing to /initialpose.
        """
        import math
        q_z = math.sin(theta / 2.0)
        q_w = math.cos(theta / 2.0)

        remote_code = f"""
import rospy
from geometry_msgs.msg import PoseWithCovarianceStamped

try:
    rospy.init_node('ssh_setpose_temp', anonymous=True, disable_signals=True)
except Exception:
    pass

pub = rospy.Publisher('/initialpose', PoseWithCovarianceStamped, queue_size=1, latch=True)
rospy.sleep(0.5)

msg = PoseWithCovarianceStamped()
msg.header.frame_id = "map"
msg.header.stamp = rospy.Time.now()

msg.pose.pose.position.x = {x}
msg.pose.pose.position.y = {y}
msg.pose.pose.position.z = 0.0

msg.pose.pose.orientation.x = 0.0
msg.pose.pose.orientation.y = 0.0
msg.pose.pose.orientation.z = {q_z}
msg.pose.pose.orientation.w = {q_w}

# Very small covariance to tell AMCL we are highly confident in this pose
cov = [0.0] * 36
cov[0] = 0.01
cov[7] = 0.01
cov[35] = 0.01
msg.pose.covariance = cov

pub.publish(msg)
rospy.sleep(0.5)
print("Pose updated to x={x}, y={y}, theta={theta}")
"""
        remote_tmp_path = "/tmp/tiago_setpose_cmd.py"
        try:
            with self.client.sftp.file(remote_tmp_path, 'w') as f:
                f.write(remote_code)
            out, err = self.client.execute_command(f"python3 {remote_tmp_path}")
            if err: print(f"Set Pose Error: {err}")
            return out
        except Exception as e:
            print(f"Failed to set pose: {e}")

    def detect_collision(self):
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
            with self.client.sftp.file(remote_tmp_path, 'w') as f:
                f.write(remote_code)
            out, err = self.client.execute_command(f"python3 {remote_tmp_path}")
            if out:
                vals = out.strip().split(',')
                if len(vals) == 3:
                    return float(vals[0]), float(vals[1]), float(vals[2])
            return 999.0, 999.0, 999.0
        except Exception as e:
            print(f"Collision detection error: {e}")
            return 999.0, 999.0, 999.0

    def goto_safe(self, x, y, theta_rad=0.0, safe_dist=0.3):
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
            with self.client.sftp.file(remote_tmp_path, 'w') as f:
                f.write(remote_code)
            out, err = self.client.execute_command(f"python3 {remote_tmp_path}")
            if err: print(f"Goto Safe Error: {err}")
            return out
        except Exception as e:
            print(f"Failed to goto_safe: {e}")


