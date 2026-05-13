import sys
import os

def capture_rgbd(client, local_prefix="snapshot"):
    """
    Captures RGB and Depth images and saves them locally in captured_data/.
    Saves as captured_data/{local_prefix}_{timestamp}_rgb.jpg and _depth.png
    """
    import datetime
    os.makedirs("captured_data", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = os.path.join("captured_data", f"{os.path.basename(local_prefix)}_{timestamp}")

    image_topic = "/xtion/rgb/image_raw"
    depth_topic = "/xtion/depth_registered/image_raw"
    temp_rgb = "/tmp/tiago_capture_rgb.jpg"
    temp_depth = "/tmp/tiago_capture_depth.png"
    
    remote_code = f"""
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import sys
import numpy as np

rospy.init_node('ssh_rgbd_capture', anonymous=True, disable_signals=True)
bridge = CvBridge()

try:
    rgb_msg = rospy.wait_for_message("{image_topic}", Image, timeout=5.0)
    rgb_img = bridge.imgmsg_to_cv2(rgb_msg, "bgr8")
    cv2.imwrite("{temp_rgb}", rgb_img)
    
    depth_msg = rospy.wait_for_message("{depth_topic}", Image, timeout=5.0)
    
    if depth_msg.encoding == '32FC1':
        depth_img = bridge.imgmsg_to_cv2(depth_msg, "32FC1")
        depth_img = (depth_img * 1000).astype(np.uint16)
    elif depth_msg.encoding == '16UC1':
        depth_img = bridge.imgmsg_to_cv2(depth_msg, "16UC1")
    else:
        print(f"Unknown depth encoding: {{depth_msg.encoding}}")
        sys.exit(1)

    cv2.imwrite("{temp_depth}", depth_img)
    print("RGBD saved successfully")

except Exception as e:
    print(e)
    sys.exit(1)
"""
    remote_script_path = "/tmp/tiago_capture_rgbd.py"
    
    try:
        with client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)
        
        print(f"Capturing RGBD...")
        out, err = client.execute_command(f"python3 {remote_script_path}")
        if "RGBD saved successfully" not in out:
            print(f"Capture failed: {out} {err}")
            return False

        print(f"Downloading to {prefix}_rgb.jpg and {prefix}_depth.png...")
        try:
            client.sftp.close()
        except Exception: pass
        client.sftp = client.client.open_sftp()
        
        rgb_path = f"{prefix}_rgb.jpg"
        depth_path = f"{prefix}_depth.png"
        client.sftp.get(temp_rgb, rgb_path)
        client.sftp.get(temp_depth, depth_path)
        return rgb_path, depth_path
        
    except Exception as e:
        print(f"Camera error: {e}")
        return False

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        prefix = sys.argv[1] if len(sys.argv) > 1 else "snapshot"
        capture_rgbd(client, prefix)
    finally:
        client.disconnect()
