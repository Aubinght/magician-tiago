import time
import os

class CameraInterface:
    def __init__(self, client):
        self.client = client
        self.image_topic = "/xtion/rgb/image_raw"
        self.temp_remote_path = "/tmp/tiago_capture.jpg"

    def capture_image(self, local_filename):
        """
        Captures an image from the robot and saves it locally.
        """
        # Python script to run ON THE ROBOT
        # We use cv_bridge to convert ROS image to OpenCV image, then save as jpg
        remote_code = f"""
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import sys

rospy.init_node('ssh_camera_capture', anonymous=True, disable_signals=True)

try:
    msg = rospy.wait_for_message("{self.image_topic}", Image, timeout=5.0)
except rospy.ROSException:
    print("Timeout waiting for image")
    sys.exit(1)

bridge = CvBridge()
try:
    # Convert to OpenCV
    cv_image = bridge.imgmsg_to_cv2(msg, "bgr8")
    # Save to file
    cv2.imwrite("{self.temp_remote_path}", cv_image)
    print("Image saved successfully")
except CvBridgeError as e:
    print(e)
    sys.exit(1)
"""
        remote_script_path = "/tmp/tiago_capture_script.py"
        
        try:
            # 1. Upload the script
            with self.client.sftp.file(remote_script_path, 'w') as f:
                f.write(remote_code)
            
            # 2. Execute the script
            print(f"Capturing image from {self.image_topic}...")
            out, err = self.client.execute_command(f"python {remote_script_path}")
            if "Image saved successfully" not in out:
                print(f"Capture failed: {out} {err}")
                return False

            # 3. Download the image
            print(f"Downloading to {local_filename}...")
            self.client.sftp.get(self.temp_remote_path, local_filename)
            return True
            
        except Exception as e:
            print(f"Camera error: {e}")
            return False

    def capture_rgbd(self, local_prefix):
        """
        Captures RGB and Depth images and saves them locally.
        Saves as {local_prefix}_rgb.jpg and {local_prefix}_depth.png
        """
        depth_topic = "/xtion/depth_registered/image_raw"
        temp_rgb = "/tmp/tiago_capture_rgb.jpg"
        temp_depth = "/tmp/tiago_capture_depth.png"
        
        # Python script to run ON THE ROBOT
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
    # 1. Capture RGB
    rgb_msg = rospy.wait_for_message("{self.image_topic}", Image, timeout=5.0)
    rgb_img = bridge.imgmsg_to_cv2(rgb_msg, "bgr8")
    cv2.imwrite("{temp_rgb}", rgb_img)
    
    # 2. Capture Depth
    # depth_registered/image_raw is usually 32FC1 (meters) or 16UC1 (mm)
    depth_msg = rospy.wait_for_message("{depth_topic}", Image, timeout=5.0)
    
    # Check encoding to handle conversion if needed
    if depth_msg.encoding == '32FC1':
        depth_img = bridge.imgmsg_to_cv2(depth_msg, "32FC1")
        # Convert to 16-bit mm for standard PNG saving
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
            # Upload script
            with self.client.sftp.file(remote_script_path, 'w') as f:
                f.write(remote_code)
            
            # Execute
            print(f"Capturing RGBD...")
            out, err = self.client.execute_command(f"python {remote_script_path}")
            if "RGBD saved successfully" not in out:
                print(f"Capture failed: {out} {err}")
                return False

            # Download files
            print(f"Downloading to {local_prefix}_rgb.jpg and {local_prefix}_depth.png...")
            self.client.sftp.get(temp_rgb, f"{local_prefix}_rgb.jpg")
            self.client.sftp.get(temp_depth, f"{local_prefix}_depth.png")
            return True
            
        except Exception as e:
            print(f"Camera error: {e}")
            return False