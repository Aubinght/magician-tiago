import json
import sys
import os

def get_current_pose(client):
    """
    Reads the current pose of the robot in the 'map' frame via TF (SSH).
    Returns a dict {x, y, yaw_deg} or None if TF is inaccessible.
    """
    remote_code = """
import json, rospy, tf, sys, math
rospy.init_node('ssh_pose_scan', anonymous=True, disable_signals=True)
l = tf.TransformListener()
rospy.sleep(1.5)
try:
    t, r = l.lookupTransform('/map', '/base_footprint', rospy.Time(0))
    euler = tf.transformations.euler_from_quaternion(r)
    print(json.dumps({'x': round(t[0], 4), 'y': round(t[1], 4),
                      'yaw_deg': round(math.degrees(euler[2]), 2)}))
except Exception as e:
    print(str(e), file=sys.stderr)
    sys.exit(1)
"""
    try:
        with client.sftp.file('/tmp/tiago_pose_scan.py', 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command("timeout 6 python3 /tmp/tiago_pose_scan.py")
        if out:
            return json.loads(out.splitlines()[-1])
        return None
    except Exception as exc:
        print(f"[pose] TF indisponible : {exc!r}")
        return None

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        pose = get_current_pose(client)
        if pose:
            print(f"Pose: x={pose['x']}, y={pose['y']}, yaw={pose['yaw_deg']}°")
        else:
            print("Failed to get pose.")
    finally:
        client.disconnect()
