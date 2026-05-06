#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.utils import get_client_and_modules

def main():
    if len(sys.argv) < 3:
        print("Usage: ./aller_a_odom.py <X> <Y> [Theta_en_degres]")
        sys.exit(1)
        
    x = float(sys.argv[1])
    y = float(sys.argv[2])
    theta_deg = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    
    import math
    theta_rad = math.radians(theta_deg)
    
    client, _, _, _, _ = get_client_and_modules()
    
    print(f"Envoi de l'objectif (repere ODOM) : X={x}, Y={y}, Theta={theta_deg} degres...")
    remote_code = f"""
import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from nav_msgs.msg import Odometry
import math
import tf.transformations

rospy.init_node('ssh_goto_odom_node', anonymous=True, disable_signals=True)

try:
    odom_msg = rospy.wait_for_message('/direct_laser_odometry/odom', Odometry, timeout=3.0)
    target_frame = odom_msg.header.frame_id
except Exception:
    target_frame = "odom"

# Utilisation du client d'action (Actionlib) pour s'assurer que le deplacement
# est termine et controle avec precision par le planificateur
ac = actionlib.SimpleActionClient("move_base", MoveBaseAction)
print("Attente du serveur move_base...")
ac.wait_for_server()

goal = MoveBaseGoal()
goal.target_pose.header.frame_id = target_frame
goal.target_pose.header.stamp = rospy.Time.now()

goal.target_pose.pose.position.x = {x}
goal.target_pose.pose.position.y = {y}

q = tf.transformations.quaternion_from_euler(0, 0, {theta_rad})
goal.target_pose.pose.orientation.x = q[0]
goal.target_pose.pose.orientation.y = q[1]
goal.target_pose.pose.orientation.z = q[2]
goal.target_pose.pose.orientation.w = q[3]

print("Goal envoye. Attente d'arrivee de l'objectif...")
ac.send_goal(goal)
ac.wait_for_result()

state = ac.get_state()
if state == actionlib.GoalStatus.SUCCEEDED:
    print("Commande (X={x}, Y={y}) atteinte avec succes !")
else:
    print("L'objectif n'a pas pu etre completement atteint (Status: " + str(state) + ")")
"""
    remote_script_path = "/tmp/tiago_goto_odom.py"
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
