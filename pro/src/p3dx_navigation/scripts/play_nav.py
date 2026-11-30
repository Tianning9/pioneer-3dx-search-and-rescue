#!/usr/bin/env python 
# -*- coding: utf-8 -*-
import roslib
import rospy  
import actionlib
import rospy
import tf
import random
import numpy as np
from actionlib_msgs.msg import *  
from geometry_msgs.msg import Pose, PoseWithCovarianceStamped, Point, Quaternion, Twist
from geometry_msgs.msg import PointStamped
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal  
global x
global y
global z

class NavTest(): 
    def callback(msg): 
        x = msg.point.x
        y = msg.point.y
        z = msg.point.z
        rospy.loginfo("coordinates:x=%f y=%f z=%f" %(msg.point.x,msg.point.y,msg.point.z))
    def listener():
        rospy.init_node('goal_publisher', anonymous=True)
        rospy.point_pub = rospy.Subscriber('/clicked_point', PointStamped, callback)
        rospy.spin()   
    def __init__(self):  
        listener()
        rospy.init_node('navigation_test', anonymous=True)  
        rospy.on_shutdown(self.shutdown)
        # set the position 
        goal_pose = Pose(Point(x, y, z), Quaternion(0.000, 0.000, 0.000, 1.000)) 
        #1.775
        # publish the message 
        self.cmd_vel_pub = rospy.Publisher('cmd_vel', Twist, queue_size=5)  
 
        # subscrive the message from move_base server
        self.move_base = actionlib.SimpleActionClient("move_base", MoveBaseAction)  
        rospy.loginfo("Waiting for move_base action server...")  
 
        # restrict the time 
        self.move_base.wait_for_server(rospy.Duration(3))  
        rospy.loginfo("Connected to move base server")  
 
        # send the message and subscribe the message 
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = 'map'
        goal.target_pose.pose = goal_pose
 
        self.move_base.send_goal(goal)
        rospy.loginfo("Sending goal...")
 
        # wait the robot to position  
        self.move_base.wait_for_result(rospy.Duration(600))  
 
        # save the time  
        running_time = rospy.Time.now() - start_time  
        rospy.loginfo("Running time: %s", running_time)
 
    def shutdown(self):
        rospy.loginfo("Stopping the robot...")
        self.move_base.cancel_goal()
        rospy.sleep(1)
        self.cmd_vel_pub.publish(Twist())
        rospy.sleep(1)
 
if __name__ == '__main__':
    try:
        NavTest()
    except rospy.ROSInterruptException:
        rospy.loginfo("Navigation test finished.") 
