#!/usr/bin/env python

import roslib
import rospy
import actionlib
import sys
import tf
import numpy as np
from std_msgs.msg import Float32MultiArray, MultiArrayLayout, MultiArrayDimension
from std_msgs.msg import String
from geometry_msgs.msg import Point32
from actionlib_msgs.msg import *
from geometry_msgs.msg import Pose, PoseWithCovarianceStamped, Point, Quaternion, Twist
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from random import sample
from math import pow, sqrt


def callback_array1(data):
    # Callback function for array1 subscriber
    rospy.loginfo(rospy.get_caller_id() + " Array1 data: %s", data.data)


def callback_array2(data):
    # Callback function for array2 subscriber
    rospy.loginfo(rospy.get_caller_id() + " Array2 data: %s", data.data)


def subscribe_data():
    # Initialize the node
    # Create the subscribers for the two arrays
    rospy.init_node('array_subscriber', anonymous=True)
    rospy.Subscriber('array1', Float32MultiArray, callback_array1)
    rospy.Subscriber('array2', Float32MultiArray, callback_array2)


if __name__ == '__main__':
    try:
        p = 0
        length = 0
        rospy.loginfo("main")
        subscribe_data()
    except rospy.ROSInterruptException:
        rospy.loginfo("Random navigation finished.")