#!/usr/bin/env python3
import json
from typing import Dict, Optional, Tuple

from .camera import CameraInterface


def pose_from_transform(tf_msg) -> Dict[str, Tuple[float, ...]]:
    t = tf_msg.transform.translation
    q = tf_msg.transform.rotation
    return {
        "translation": (float(t.x), float(t.y), float(t.z)),
        "quaternion": (float(q.x), float(q.y), float(q.z), float(q.w)),
    }


def capture_pair(*args, **kwargs):
    raise RuntimeError(
        "capture_pair() now requires ROS1/rospy and should be called on the robot side. "
        "Use capture_rgbd_with_pose() from main.py instead."
    )


def capture_rgbd_with_pose(camera: CameraInterface, parent: str = 'map', child: str = 'xtion_depth_optical_frame') -> Optional[Dict]:
    """Capture RGBD and the matching pose on the robot, without any local ROS dependency.

    This runs a small ROS1/rospy script over SSH, so `main.py` stays importable on macOS.
    Returns a dict with keys: translation, quaternion, rgb_path, depth_path.
    """
    import os
    import datetime

    os.makedirs("captured_data", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = os.path.join("captured_data", f"snapshot_{timestamp}")

    depth_topic = "/xtion/depth_registered/image_raw"
    rgb_topic = camera.image_topic
    remote_rgb = "/tmp/tiago_capture_rgb.jpg"
    remote_depth = "/tmp/tiago_capture_depth.png"

    remote_code = f"""
import json
import sys
import numpy as np
import cv2
import rospy
import tf2_ros
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

rospy.init_node('ssh_rgbd_pose_capture', anonymous=True, disable_signals=True)
bridge = CvBridge()

try:
    rgb_msg = rospy.wait_for_message('{rgb_topic}', Image, timeout=5.0)
    depth_msg = rospy.wait_for_message('{depth_topic}', Image, timeout=5.0)

    rgb_img = bridge.imgmsg_to_cv2(rgb_msg, 'bgr8')
    cv2.imwrite('{remote_rgb}', rgb_img)

    if depth_msg.encoding == '32FC1':
        depth_img = bridge.imgmsg_to_cv2(depth_msg, '32FC1')
        depth_img = (depth_img * 1000).astype(np.uint16)
    elif depth_msg.encoding == '16UC1':
        depth_img = bridge.imgmsg_to_cv2(depth_msg, '16UC1')
    else:
        print(f'Unknown depth encoding: {{depth_msg.encoding}}')
        sys.exit(1)

    cv2.imwrite('{remote_depth}', depth_img)

    tf_buffer = tf2_ros.Buffer()
    tf_listener = tf2_ros.TransformListener(tf_buffer)
    try:
        tf_msg = tf_buffer.lookup_transform('{parent}', '{child}', rospy.Time(0), rospy.Duration(3.0))
        t = tf_msg.transform.translation
        q = tf_msg.transform.rotation
        pose = {{
            'translation': (float(t.x), float(t.y), float(t.z)),
            'quaternion': (float(q.x), float(q.y), float(q.z), float(q.w)),
        }}
    except Exception:
        pose = {{
            'translation': (0.0, 0.0, 0.0),
            'quaternion': (0.0, 0.0, 0.0, 1.0),
        }}

    print(json.dumps(pose))
except Exception as e:
    print(e)
    sys.exit(1)
"""

    remote_script_path = "/tmp/tiago_capture_rgbd_pose.py"
    try:
        with camera.client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)

        out, err = camera.client.execute_command(f"python3 {remote_script_path}")
        if not out:
            camera.client.execute_command(f"test -f {remote_rgb} && echo ok")

        if not out and err:
            print(err)

        pose = json.loads(out.splitlines()[-1]) if out else {
            'translation': (0.0, 0.0, 0.0),
            'quaternion': (0.0, 0.0, 0.0, 1.0),
        }

        try:
            camera.client.sftp.close()
        except Exception:
            pass
        camera.client.sftp = camera.client.client.open_sftp()

        rgb_path = f"{prefix}_rgb.jpg"
        depth_path = f"{prefix}_depth.png"
        camera.client.sftp.get(remote_rgb, rgb_path)
        camera.client.sftp.get(remote_depth, depth_path)

        pose.update({'rgb_path': rgb_path, 'depth_path': depth_path})
        return pose
    except Exception as e:
        print(f'Camera pose error: {e}')
        return None
    
