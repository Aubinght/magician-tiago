import rospy
import tf2_ros
import geometry_msgs.msg
import time

def get_tf(tf_buffer, parent, child, timeout=3.0):
    try:
        return tf_buffer.lookup_transform(
            parent, child, rospy.Time(0), rospy.Duration(timeout)
        )
    except Exception as e:
        print(f"TF error {parent}->{child}: {e}")
        return None

def print_pose(label, tf_msg):
    t = tf_msg.transform.translation
    q = tf_msg.transform.rotation
    print(f"{label}: translation=({t.x:.6f}, {t.y:.6f}, {t.z:.6f}), "
          f"quaternion=({q.x:.6f}, {q.y:.6f}, {q.z:.6f}, {q.w:.6f})")

def main():
    rospy.init_node("ssh_rtabmap_pose_capture", anonymous=True, disable_signals=True)

    tf_buffer = tf2_ros.Buffer()
    tf_listener = tf2_ros.TransformListener(tf_buffer)

    # TODO: change these if needed
    parent_frame = "map"
    child_frame = "camera_depth_optical_frame"

    # wait a little to fill TF buffer
    time.sleep(1.0)

    print("=== Pose 0 ===")
    tf0 = get_tf(tf_buffer, parent_frame, child_frame)
    if tf0:
        print_pose("pose0", tf0)

    # wait and grab another pose
    time.sleep(2.0)

    print("=== Pose 1 ===")
    tf1 = get_tf(tf_buffer, parent_frame, child_frame)
    if tf1:
        print_pose("pose1", tf1)

if __name__ == "__main__":
    main()