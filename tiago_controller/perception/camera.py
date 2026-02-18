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
