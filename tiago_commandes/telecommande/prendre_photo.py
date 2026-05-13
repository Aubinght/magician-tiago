import sys
import os

def capture_image(client, local_filename="snapshot.jpg"):
    """
    Captures an image from the robot and saves it locally in captured_data/.
    """
    import datetime
    os.makedirs("captured_data", exist_ok=True)
    base, ext = os.path.splitext(os.path.basename(local_filename))
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    final_local_path = os.path.join("captured_data", f"{base}_{timestamp}{ext}")

    image_topic = "/xtion/rgb/image_raw"
    temp_remote_path = "/tmp/tiago_capture.jpg"

    remote_code = f"""
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import sys

rospy.init_node('ssh_camera_capture', anonymous=True, disable_signals=True)

try:
    msg = rospy.wait_for_message("{image_topic}", Image, timeout=5.0)
except rospy.ROSException:
    print("Timeout waiting for image")
    sys.exit(1)

bridge = CvBridge()
try:
    cv_image = bridge.imgmsg_to_cv2(msg, "bgr8")
    cv2.imwrite("{temp_remote_path}", cv_image)
    print("Image saved successfully")
except CvBridgeError as e:
    print(e)
    sys.exit(1)
"""
    remote_script_path = "/tmp/tiago_capture_script.py"
    
    try:
        with client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)
        
        print(f"Capturing image from {image_topic}...")
        out, err = client.execute_command(f"python3 {remote_script_path}")
        if "Image saved successfully" not in out:
            print(f"Capture failed: {out} {err}")
            return False

        print(f"Downloading to {final_local_path}...")
        try:
            client.sftp.close()
        except Exception: pass
        client.sftp = client.client.open_sftp()
        
        client.sftp.get(temp_remote_path, final_local_path)
        return True
        
    except Exception as e:
        print(f"Camera error: {e}")
        return False

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        filename = sys.argv[1] if len(sys.argv) > 1 else "snapshot.jpg"
        capture_image(client, filename)
    finally:
        client.disconnect()
