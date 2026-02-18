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

