import sys
import os

def set_pose(client, x, y, theta=0.0):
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
        with client.sftp.file(remote_tmp_path, 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command(f"python3 {remote_tmp_path}")
        if err: print(f"Set Pose Error: {err}")
        return out
    except Exception as e:
        print(f"Failed to set pose: {e}")

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        if len(sys.argv) >= 3:
            x = float(sys.argv[1])
            y = float(sys.argv[2])
            theta = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
            set_pose(client, x, y, theta)
        else:
            print("Usage: python3 set_pose.py <X> <Y> [Theta]")
    finally:
        client.disconnect()
