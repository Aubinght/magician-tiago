#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.utils import get_client_and_modules

def main():
    client, _, _, _, _ = get_client_and_modules()
    
    print("Recuperation des coordonnees GPS...")
    # Script python execute a distance pour lire le fix GPS (si disponible) ou l'odometrie
    remote_code = """
import rospy
import sys

rospy.init_node('ssh_gps_reader', anonymous=True, disable_signals=True)

try:
    from sensor_msgs.msg import NavSatFix
    msg = rospy.wait_for_message('/gps/fix', NavSatFix, timeout=2.0)
    print(f"GPS Fix -> Latitude: {msg.latitude}, Longitude: {msg.longitude}, Altitude: {msg.altitude}")
except Exception:
    try:
        from nav_msgs.msg import Odometry
        msg = rospy.wait_for_message('/direct_laser_odometry/odom', Odometry, timeout=5.0)
        print(f"Laser Odom -> X: {msg.pose.pose.position.x}, Y: {msg.pose.pose.position.y}, Z: {msg.pose.pose.position.z}")
    except Exception as e:
        print("Impossible de recuperer la position ou l'odometrie:", e)
        sys.exit(1)
"""
    remote_script_path = "/tmp/tiago_get_gps.py"
    try:
        with client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)
        
        out, err = client.execute_command(f"python3 {remote_script_path}")
        print("Resultat :", out)
        if err: 
            print("Erreur :", err)
    except Exception as e:
        print("Erreur lors de la recuperation du GPS :", e)
    finally:
        client.disconnect()

if __name__ == "__main__":
    main()
