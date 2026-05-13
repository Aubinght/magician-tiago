import sys

def get_camera_info(client, topic="/xtion/rgb/camera_info"):
    """
    Executes a ROS 1 script to get intrinsic camera parameters.
    """
    remote_code = f"""
import rospy
from sensor_msgs.msg import CameraInfo
import sys

def main():
    rospy.init_node('ssh_caminfo_node', anonymous=True, disable_signals=True)
    try:
        msg = rospy.wait_for_message('{topic}', CameraInfo, timeout=3.0)
        K = msg.K
        fx, fy, cx, cy = K[0], K[4], K[2], K[5]
        print(f"fx={{fx:.2f}} fy={{fy:.2f}} cx={{cx:.2f}} cy={{cy:.2f}}")
    except rospy.ROSException:
        print(f"Erreur : Aucun message recu sur le topic '{{topic}}' apres 3 secondes. Verifiez le nom du topic.")
    except Exception as e:
        print(f"Erreur: {{e}}")

if __name__ == '__main__':
    main()
"""
    remote_script_path = "/tmp/tiago_get_caminfo.py"
    try:
        with client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)
        out, err = client.execute_command(f"python3 {remote_script_path}")
        if out:
            return out.strip()
        return err.strip()
    except Exception as e:
        return f"Camera info error: {e}"

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        topic = sys.argv[1] if len(sys.argv) > 1 else "/xtion/rgb/camera_info"
        print(f"Fetching CameraInfo from {topic}...")
        print(get_camera_info(client, topic=topic))
    finally:
        client.disconnect()
