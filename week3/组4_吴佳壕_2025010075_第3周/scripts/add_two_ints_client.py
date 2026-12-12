#!/usr/bin/env python3

import sys
import rospy
from beginner_tutorials.srv import AddTwoInts

if len(sys.argv) != 3:
    print("Usage: add_two_ints_client.py a b")
    sys.exit(1)

a = int(sys.argv[1])
b = int(sys.argv[2])

rospy.init_node("add_two_ints_client")

rospy.wait_for_service("/add_two_ints")

add_two_ints = rospy.ServiceProxy("/add_two_ints", AddTwoInts)

response = add_two_ints(a, b)

print("%d + %d = %d" % (a, b, response.sum))