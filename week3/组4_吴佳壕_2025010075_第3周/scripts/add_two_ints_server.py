#!/usr/bin/env python3

import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse

def handle_add_two_ints(req):
    result = req.a + req.b
    rospy.loginfo("%d + %d = %d", req.a, req.b, result)
    return AddTwoIntsResponse(result)

rospy.init_node("add_two_ints_server")

service = rospy.Service("/add_two_ints", AddTwoInts, handle_add_two_ints)

rospy.loginfo("AddTwoInts service is ready.")

rospy.spin()