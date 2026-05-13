#!/usr/bin/env python3
import json
from typing import Dict, Optional, Tuple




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
        "Use capture_rgbd_with_pose_fk() from main.py instead."
    )


def capture_rgbd_with_pose(client, parent: str = 'map', child: str = 'xtion_depth_optical_frame') -> Optional[Dict]:
    """Capture RGBD and the matching pose on the robot, without any local ROS dependency.

    Legacy version — prefer capture_rgbd_with_pose_fk() which adds:
    - head stability gating before capture (avoids aberrant poses from the PAL head manager)
    - explicit FK decomposition T_map_base @ T_base_cam
    - head_joints audit log in the returned dict

    This runs a small ROS1/rospy script over SSH, so `main.py` stays importable on macOS.
    Returns a dict with keys: translation, quaternion, rgb_path, depth_path.
    """
    import os
    import datetime

    os.makedirs("captured_data", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = os.path.join("captured_data", f"snapshot_{timestamp}")

    depth_topic = "/xtion/depth_registered/image_raw"
    rgb_topic = "/xtion/rgb/image_raw"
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
    tf_buffer = tf2_ros.Buffer(rospy.Duration(10.0))
    tf_listener = tf2_ros.TransformListener(tf_buffer)
    rospy.sleep(0.3)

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

    try:
        # Utilise le timestamp de l'image RGB pour synchroniser pose et image
        tf_msg = tf_buffer.lookup_transform('{parent}', '{child}', rgb_msg.header.stamp, rospy.Duration(2.0))
        t = tf_msg.transform.translation
        q = tf_msg.transform.rotation
        pose = {{
            'translation': (float(t.x), float(t.y), float(t.z)),
            'quaternion': (float(q.x), float(q.y), float(q.z), float(q.w)),
        }}
        print(f"TF_OK: {{t.x:.3f}} {{t.y:.3f}} {{t.z:.3f}}", file=sys.stderr)
    except Exception as tf_err:
        print(f"TF_FAIL: {{tf_err}}", file=sys.stderr)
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
        with client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)

        out, err = client.execute_command(f"python3 {remote_script_path}")
        if err and err.strip():
            for line in err.strip().splitlines():
                print(f"[capture] {line}")

        pose = json.loads(out.splitlines()[-1]) if out else {
            'translation': (0.0, 0.0, 0.0),
            'quaternion': (0.0, 0.0, 0.0, 1.0),
        }

        try:
            client.sftp.close()
        except Exception:
            pass
        client.sftp = client.client.open_sftp()

        rgb_path = f"{prefix}_rgb.jpg"
        depth_path = f"{prefix}_depth.png"
        client.sftp.get(remote_rgb, rgb_path)
        client.sftp.get(remote_depth, depth_path)

        pose.update({'rgb_path': rgb_path, 'depth_path': depth_path})
        return pose
    except Exception as e:
        print(f'Camera pose error: {e}')
        return None


def capture_rgbd_with_pose_fk(
    client,
    head_tilt_rad: Optional[float] = None,
    head_tol_rad: float = 0.02,
    head_stable_s: float = 5.0,
    parent_map: str = 'map',
    parent_base: str = 'base_footprint',
    child_cam: str = 'xtion_depth_optical_frame',
) -> Optional[Dict]:
    """Capture RGB-D + pose via explicit FK decomposition (map→base @ base→camera).

    Compared to capture_rgbd_with_pose():
    - If head_tilt_rad is given, waits until head_2_joint is at that angle
      (±head_tol_rad) and stable before triggering the capture. Prevents
      captures taken while the PAL head manager is overriding the commanded tilt.
    - Pose = T_map_base @ T_base_cam (explicit two-step TF lookup), making the
      dependency on laser localization vs. joint kinematics explicit.
    - Returns 'head_joints' {'head_1': rad, 'head_2': rad} for post-hoc audit
      of actual vs. commanded angle, and 'pose_source' ('fk' or 'fallback_zero').

    Return format (strict superset of capture_rgbd_with_pose):
        {'translation': [x,y,z], 'quaternion': [qx,qy,qz,qw],
         'rgb_path': str, 'depth_path': str,
         'head_joints': {'head_1': float|None, 'head_2': float|None},
         'pose_source': 'fk'|'fallback_zero'}
    """
    import os
    import datetime

    os.makedirs("captured_data", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = os.path.join("captured_data", f"snapshot_{timestamp}")

    depth_topic = "/xtion/depth_registered/image_raw"
    rgb_topic   = "/xtion/rgb/image_raw"
    remote_rgb   = "/tmp/tiago_capture_rgb.jpg"
    remote_depth = "/tmp/tiago_capture_depth.png"
    head_tilt_repr = repr(head_tilt_rad)

    remote_code = f"""
import json, sys, time
import numpy as np
import cv2
import rospy, tf2_ros
from sensor_msgs.msg import Image, JointState
from cv_bridge import CvBridge

rospy.init_node('ssh_rgbd_pose_fk', anonymous=True, disable_signals=True)
bridge    = CvBridge()
tf_buffer = tf2_ros.Buffer(rospy.Duration(10.0))
tf_listener = tf2_ros.TransformListener(tf_buffer)
rospy.sleep(0.3)

# -- Head stability gate --
commanded_tilt = {head_tilt_repr}
if commanded_tilt is not None:
    deadline    = time.time() + {head_stable_s}
    stable_since = None
    while time.time() < deadline:
        try:
            js    = rospy.wait_for_message('/joint_states', JointState, timeout=1.0)
            names = list(js.name)
            if 'head_2_joint' not in names:
                break
            angle = float(js.position[names.index('head_2_joint')])
            vel   = float(js.velocity[names.index('head_2_joint')]) if js.velocity else 0.0
            if abs(angle - commanded_tilt) < {head_tol_rad} and abs(vel) < 0.01:
                if stable_since is None:
                    stable_since = time.time()
                elif time.time() - stable_since >= 0.10:
                    print(f"FK: tete stable a {{angle:.4f}} rad (commande={{commanded_tilt:.4f}})", file=sys.stderr)
                    break
            else:
                stable_since = None
        except Exception as e_js:
            print(f"FK: joint_states: {{e_js}}", file=sys.stderr)
            break
    else:
        print("FK: timeout stabilisation tete", file=sys.stderr)

# -- Capture images --
try:
    rgb_msg   = rospy.wait_for_message('{rgb_topic}', Image, timeout=5.0)
    depth_msg = rospy.wait_for_message('{depth_topic}', Image, timeout=5.0)
    rgb_img = bridge.imgmsg_to_cv2(rgb_msg, 'bgr8')
    cv2.imwrite('{remote_rgb}', rgb_img)
    if depth_msg.encoding == '32FC1':
        depth_img = (bridge.imgmsg_to_cv2(depth_msg, '32FC1') * 1000).astype(np.uint16)
    elif depth_msg.encoding == '16UC1':
        depth_img = bridge.imgmsg_to_cv2(depth_msg, '16UC1')
    else:
        print(f'Encodage depth inconnu: {{depth_msg.encoding}}', file=sys.stderr)
        sys.exit(1)
    cv2.imwrite('{remote_depth}', depth_img)
except Exception as e_cap:
    print(f'FK capture images: {{e_cap}}', file=sys.stderr)
    sys.exit(1)

# -- FK helpers (no external deps beyond numpy) --
def _tf_to_mat(tf_msg):
    t = tf_msg.transform.translation
    q = tf_msg.transform.rotation
    x, y, z, w = q.x, q.y, q.z, q.w
    R = np.array([
        [1-2*(y*y+z*z),  2*(x*y-w*z),  2*(x*z+w*y)],
        [  2*(x*y+w*z),1-2*(x*x+z*z),  2*(y*z-w*x)],
        [  2*(x*z-w*y),  2*(y*z+w*x),1-2*(x*x+y*y)],
    ])
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = [t.x, t.y, t.z]
    return T

def _mat_to_quat(R):
    # Shepperd method — returns (x, y, z, w)
    tr = R[0,0] + R[1,1] + R[2,2]
    if tr > 0:
        s = 0.5 / np.sqrt(tr + 1.0)
        return (R[2,1]-R[1,2])*s, (R[0,2]-R[2,0])*s, (R[1,0]-R[0,1])*s, 0.25/s
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = 2.0 * np.sqrt(1.0 + R[0,0] - R[1,1] - R[2,2])
        return 0.25*s, (R[0,1]+R[1,0])/s, (R[0,2]+R[2,0])/s, (R[2,1]-R[1,2])/s
    elif R[1,1] > R[2,2]:
        s = 2.0 * np.sqrt(1.0 + R[1,1] - R[0,0] - R[2,2])
        return (R[0,1]+R[1,0])/s, 0.25*s, (R[1,2]+R[2,1])/s, (R[0,2]-R[2,0])/s
    else:
        s = 2.0 * np.sqrt(1.0 + R[2,2] - R[0,0] - R[1,1])
        return (R[0,2]+R[2,0])/s, (R[1,2]+R[2,1])/s, 0.25*s, (R[1,0]-R[0,1])/s

# -- FK pose: T_map_cam = T_map_base @ T_base_cam --
stamp       = rgb_msg.header.stamp
pose_source = 'fk'
try:
    T_map_base = _tf_to_mat(tf_buffer.lookup_transform('{parent_map}',  '{parent_base}', stamp, rospy.Duration(2.0)))
    T_base_cam = _tf_to_mat(tf_buffer.lookup_transform('{parent_base}', '{child_cam}',   stamp, rospy.Duration(2.0)))
    T = T_map_base @ T_base_cam
    qx, qy, qz, qw = [float(v) for v in _mat_to_quat(T[:3, :3])]
    norm = np.sqrt(qx*qx + qy*qy + qz*qz + qw*qw)
    if norm > 0:
        qx, qy, qz, qw = qx/norm, qy/norm, qz/norm, qw/norm
    translation = (float(T[0,3]), float(T[1,3]), float(T[2,3]))
    quaternion  = (qx, qy, qz, qw)
    print(f"FK_OK: {{translation[0]:.3f}} {{translation[1]:.3f}} {{translation[2]:.3f}}", file=sys.stderr)
except Exception as e_tf:
    print(f"FK_FAIL: {{e_tf}}", file=sys.stderr)
    translation = (0.0, 0.0, 0.0)
    quaternion  = (0.0, 0.0, 0.0, 1.0)
    pose_source = 'fallback_zero'

# -- Head joint angles at capture time (for audit log) --
head_joints = {{'head_1': None, 'head_2': None}}
try:
    js    = rospy.wait_for_message('/joint_states', JointState, timeout=1.0)
    names = list(js.name)
    head_joints = {{
        'head_1': float(js.position[names.index('head_1_joint')]) if 'head_1_joint' in names else None,
        'head_2': float(js.position[names.index('head_2_joint')]) if 'head_2_joint' in names else None,
    }}
except Exception:
    pass

print(json.dumps({{'translation': list(translation), 'quaternion': list(quaternion),
                    'head_joints': head_joints, 'pose_source': pose_source}}))
"""

    remote_script_path = "/tmp/tiago_capture_rgbd_pose_fk.py"
    try:
        with client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)

        out, err = client.execute_command(f"python3 {remote_script_path}")
        if err and err.strip():
            for line in err.strip().splitlines():
                print(f"[capture_fk] {line}")

        pose = json.loads(out.splitlines()[-1]) if out else {
            'translation':  [0.0, 0.0, 0.0],
            'quaternion':   [0.0, 0.0, 0.0, 1.0],
            'head_joints':  {'head_1': None, 'head_2': None},
            'pose_source':  'fallback_zero',
        }

        try:
            client.sftp.close()
        except Exception:
            pass
        client.sftp = client.client.open_sftp()

        rgb_path   = f"{prefix}_rgb.jpg"
        depth_path = f"{prefix}_depth.png"
        client.sftp.get(remote_rgb,   rgb_path)
        client.sftp.get(remote_depth, depth_path)

        pose.update({'rgb_path': rgb_path, 'depth_path': depth_path})
        return pose
    except Exception as e:
        print(f'Camera FK pose error: {e}')
        return None

