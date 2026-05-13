import time

def move(client, linear_x, angular_z, duration=1.0):
    """
    Moves the robot by publishing to cmd_vel for a duration.
    """
    cmd_vel_topic = "/mobile_base_controller/cmd_vel"
    remote_code = f"""
import rospy
from geometry_msgs.msg import Twist
import time

try:
    rospy.init_node('ssh_mover_temp', anonymous=True, disable_signals=True)
except Exception:
    pass # node likely already exists or issue

pub = rospy.Publisher('{cmd_vel_topic}', Twist, queue_size=1)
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
    remote_tmp_path = "/tmp/tiago_move_cmd.py"
    try:
        with client.sftp.file(remote_tmp_path, 'w') as f:
            f.write(remote_code)
        
        out, err = client.execute_command(f"python3 {remote_tmp_path}")
        if err: print(f"Move Error: {err}")
        return out
    except Exception as e:
        print(f"Failed to move: {e}")
