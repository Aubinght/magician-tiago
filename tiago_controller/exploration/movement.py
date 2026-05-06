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

