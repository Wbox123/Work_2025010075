#!/usr/bin/env python3

import rospy
import tf2_ros
from turtlesim.msg import Pose
from geometry_msgs.msg import TransformStamped
from tf.transformations import quaternion_from_euler

origin = None

def pose_callback(msg):
    global origin

    if origin is None:
        origin = (msg.x, msg.y)

    t = TransformStamped()

    t.header.stamp = rospy.Time.now()
    t.header.frame_id = "odom"
    t.child_frame_id = "base_link"

    t.transform.translation.x = msg.x - origin[0]
    t.transform.translation.y = msg.y - origin[1]
    t.transform.translation.z = 0.0

    q = quaternion_from_euler(0, 0, msg.theta)

    t.transform.rotation.x = q[0]
    t.transform.rotation.y = q[1]
    t.transform.rotation.z = q[2]
    t.transform.rotation.w = q[3]

    broadcaster.sendTransform(t)

rospy.init_node("pose_to_tf")

broadcaster = tf2_ros.TransformBroadcaster()

rospy.Subscriber("/turtle1/pose", Pose, pose_callback)

rospy.loginfo("Publishing odom -> base_link TF")

rospy.spin()