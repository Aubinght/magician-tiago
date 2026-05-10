#!/usr/bin/env python3
import rospy
import tf2_ros
import time


def get_tf(tf_buffer, parent, child, timeout=3.0):
    try:
        return tf_buffer.lookup_transform(
            parent, child, rospy.Time(0), rospy.Duration(timeout)
        )
    except Exception as e:
        rospy.logerr(f"TF error {parent}->{child}: {e}")
        return None


def print_pose(label, tf_msg):
    t = tf_msg.transform.translation
    q = tf_msg.transform.rotation
    rospy.loginfo(f"{label}: translation=({t.x:.6f}, {t.y:.6f}, {t.z:.6f}), "
                  f"quaternion=({q.x:.6f}, {q.y:.6f}, {q.z:.6f}, {q.w:.6f})")


def main():
    rospy.init_node("capture_pose", anonymous=True, disable_signals=True)

    # paramètres ROS (peuvent être passés via roslaunch / rosrun avec _param:=value)
    parent_frame = rospy.get_param('~parent_frame', 'map')
    child_frame = rospy.get_param('~child_frame', 'camera_depth_optical_frame')
    initial_wait = float(rospy.get_param('~initial_wait', 1.0))
    between_wait = float(rospy.get_param('~between_wait', 2.0))

    tf_buffer = tf2_ros.Buffer()
    tf_listener = tf2_ros.TransformListener(tf_buffer)

    # attendre un peu pour remplir le buffer TF
    time.sleep(initial_wait)

    rospy.loginfo("=== Pose 0 ===")
    tf0 = get_tf(tf_buffer, parent_frame, child_frame)
    if tf0:
        print_pose("pose0", tf0)

    time.sleep(between_wait)

    rospy.loginfo("=== Pose 1 ===")
    tf1 = get_tf(tf_buffer, parent_frame, child_frame)
    if tf1:
        print_pose("pose1", tf1)


if __name__ == "__main__":
    main()
