#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.utils import get_client_and_modules

def main():
    client, _, _, _, _ = get_client_and_modules()
    
    print("Recuperation des donnees laser (avant et arriere)...")
    remote_code = """
import rospy
import numpy as np

rospy.init_node('ssh_laser_reader', anonymous=True, disable_signals=True)

def analyze_laser(topic, label):
    try:
        from sensor_msgs.msg import LaserScan
        msg = rospy.wait_for_message(topic, LaserScan, timeout=2.0)
        ranges = np.array(msg.ranges)
        
        # Filtrer range_min / range_max et inf/nan
        valid = ranges[(np.isfinite(ranges)) & (ranges > msg.range_min) & (ranges < msg.range_max)]
        
        if len(valid) > 0:
            min_dist = np.min(valid)
            print(f"[{label}] Obstacle au plus proche : {min_dist:.2f} m")
            
            # Distance specifiquement _droit devant_ / dans l'axe (centre du tableau ranges)
            center_idx = len(ranges) // 2
            center_dist = ranges[center_idx]
            if np.isfinite(center_dist) and msg.range_min < center_dist < msg.range_max:
                print(f"[{label}] Obstacle dans l'axe : {center_dist:.2f} m")
            else:
                print(f"[{label}] Pas d'obstacle majeur dans l'axe.")
        else:
            print(f"[{label}] Aucun obstacle detecte.")
    except Exception as e:
        print(f"[{label}] Impossible de lire '{topic}' (Pas de donnees)")

analyze_laser('/scan_raw', 'Avant (Principal)')
analyze_laser('/scan_rear_raw', 'Arriere')
"""
    remote_script_path = "/tmp/tiago_get_laser.py"
    try:
        with client.sftp.file(remote_script_path, 'w') as f:
            f.write(remote_code)
        
        out, err = client.execute_command(f"python3 {remote_script_path}")
        print(out.strip())
        if err: 
            print("Erreur:", err.strip())
    except Exception as e:
        print(f"Erreur d'execution SSH: {e}")
    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
