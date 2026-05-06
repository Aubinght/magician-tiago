import time
import os

class CameraInterface:
    def __init__(self, client):
        self.client = client
        self.image_topic = "/xtion/rgb/image_raw"
        self.temp_remote_path = "/tmp/tiago_capture.jpg"

    def capture_image(self, local_filename="snapshot.jpg"):
        """
        Captures an image from the robot and saves it locally in captured_data/.
        """
        import datetime
        os.makedirs("captured_data", exist_ok=True)
        # S'assure que le fichier va dans captured_data avec un timestamp
        base, ext = os.path.splitext(os.path.basename(local_filename))
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        final_local_path = os.path.join("captured_data", f"{base}_{timestamp}{ext}")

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
            print(f"Downloading to {final_local_path}...")
            try:
                self.client.sftp.close()
            except Exception: pass
            self.client.sftp = self.client.client.open_sftp()
            
            self.client.sftp.get(self.temp_remote_path, final_local_path)
            return True
            
        except Exception as e:
            print(f"Camera error: {e}")
            return False

    def capture_rgbd(self, local_prefix="snapshot"):
        """
        Captures RGB and Depth images and saves them locally in captured_data/.
        Saves as captured_data/{local_prefix}_{timestamp}_rgb.jpg and _depth.png
        """
        import datetime
        os.makedirs("captured_data", exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = os.path.join("captured_data", f"{os.path.basename(local_prefix)}_{timestamp}")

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
            print(f"Downloading to {prefix}_rgb.jpg and {prefix}_depth.png...")
            try:
                self.client.sftp.close()
            except Exception: pass
            self.client.sftp = self.client.client.open_sftp()
            
            self.client.sftp.get(temp_rgb, f"{prefix}_rgb.jpg")
            self.client.sftp.get(temp_depth, f"{prefix}_depth.png")
            return True
            
        except Exception as e:
            print(f"Camera error: {e}")
            return False

    def get_camera_info(self, topic="/xtion/rgb/camera_info"):
        """
        Executes a ROS 2 script to get intrinsic camera parameters.
        """
        remote_code = f"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo
import sys

class CamInfo(Node):
    def __init__(self):
        super().__init__('caminfo')
        self.sub = self.create_subscription(
            CameraInfo,
            '{topic}',
            self.cb,
            10)

    def cb(self, msg: CameraInfo):
        K = msg.k  # 3x3 row-major
        fx, fy, cx, cy = K[0], K[4], K[2], K[5]
        print(f"fx={{fx:.2f}} fy={{fy:.2f}} cx={{cx:.2f}} cy={{cy:.2f}}")
        sys.exit(0)

def main():
    rclpy.init()
    node = CamInfo()
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    except Exception as e:
        print(f"Error: {{e}}")
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
"""
        remote_script_path = "/tmp/tiago_get_caminfo.py"
        try:
            with self.client.sftp.file(remote_script_path, 'w') as f:
                f.write(remote_code)
            out, err = self.client.execute_command(f"python3 {remote_script_path}")
            if out:
                return out.strip()
            return err.strip()
        except Exception as e:
            return f"Camera info error: {e}"