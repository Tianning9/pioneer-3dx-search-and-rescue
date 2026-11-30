#!/usr/bin/env python
# -*- coding: utf-8 -*-

import roslib
import rospy
import actionlib
import sys
import tf
import numpy as np
from common_msgs.msg import objLocation
from common_msgs.msg import objG
from std_msgs.msg import Float32MultiArray, MultiArrayLayout, MultiArrayDimension
from std_msgs.msg import String
from geometry_msgs.msg import Point32
from actionlib_msgs.msg import *
from geometry_msgs.msg import Pose, PoseWithCovarianceStamped, Point, Quaternion, Twist
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from random import sample
from math import pow, sqrt

global p
global array1
global array2
global length
rospy.init_node('array_subscriber', anonymous=True)

"""
def callback_array1(data):
    # Callback function for array1 subscriber
    rospy.loginfo(rospy.get_caller_id() + " Array1 data: %s", data.data)
    #rospy.set_param('my_global_array1', data.data)
    #my_array = [1, 2, 3, 4]
    #rospy.set_param('my_global_array', my_array)


def callback_array2(data):
    # Callback function for array2 subscriber
    rospy.loginfo(rospy.get_caller_id() + " Array2 data: %s", data.data)
    #array2 = data.data
    rospy.set_param('my_global_array2', data.data)


def subscribe_data():
    # Initialize the node
    # Create the subscribers for the two arrays
    rospy.Subscriber('array1', Float32MultiArray, callback_array1)
    rospy.Subscriber('array2', Float32MultiArray, callback_array2)
    #array2 = rospy.get_param('my_global_array2')
    # length = len(array1)
    #rospy.loginfo(array2)
    # F7=0
    # Spin the node
    # rospy.spin()

"""


def callback_array1(data):
    # Callback function for array1 subscriber
    rospy.loginfo(rospy.get_caller_id() + " Array1 data: %s", data.data)


def callback_array2(data):
    # Callback function for array2 subscriber
    rospy.loginfo(rospy.get_caller_id() + " Array2 data: %s", data.data)


def subscribe_data():
    # Initialize the node
    # Create the subscribers for the two arrays
    rospy.Subscriber('array1', Float32MultiArray, callback_array1)
    rospy.Subscriber('array2', Float32MultiArray, callback_array2)


class NavTest:
    def __init__(self):

        """
        #my_global_array1 = rospy.get_param('my_global_array1')
        #my_global_array2 = rospy.get_param('my_global_array2')
        #print(my_global_array2)
        #length = len(my_global_array1)
        #rospy.loginfo(my_global_array1)
        #rospy.loginfo(my_global_array2)
        #rospy.loginfo(length)
        rospy.loginfo("NavTest")
        # rospy.init_node('random_navigation', anonymous=True)
        """
        """
        rospy.on_shutdown(self.shutdown)
        self.rest_time = rospy.get_param("~rest_time", 2)
        goal_states = ['PENDING', 'ACTIVE', 'PREEMPTED',
                       'SUCCEEDED', 'ABORTED', 'REJECTED',
                       'PREEMPTING', 'RECALLING', 'RECALLED',
                       'LOST']

        locations = dict()
        # position
        num = 0
        rospy.loginfo(length)
        rospy.loginfo("1")
        while num < length:
            locations[num] = Pose(Point(array1[num], array2[num], 1), Quaternion(0.000, 0.000, 0.000, 0.000))
            num += 1
            rospy.loginfo("1")
        # publish message  
        self.cmd_vel_pub = rospy.Publisher('cmd_vel', Twist, queue_size=5)

        self.move_base = actionlib.SimpleActionClient("move_base", MoveBaseAction)

        rospy.loginfo("Waiting for move_base action server...")

        self.move_base.wait_for_server(rospy.Duration(3))
        rospy.loginfo("Connected to move base server")

        # save the initial position

        initial_pose = PoseWithCovarianceStamped()  
 
        # save variables
        n_locations = 2*length-1
        n_goals = 0  
        n_successes = 0
        #i = n_locations  
        i=0
        
        symbol = 0
        distance_traveled = 0  #set the distance
        start_time = rospy.Time.now() #set the inital time
        running_time = 0  
        location = 0  #set current position
        last_location = 0  #set last position
 
        # make sure the initial position
        while initial_pose.header.stamp == "":  
            rospy.sleep(1)  
 
        rospy.loginfo("Starting navigation test")  
 
        # main  
        while not rospy.is_shutdown():    
            if n_goals != n_locations:  
                location = i
                #sequence =['p1','p2','p3','p4','p5','p6','p7']
            else:
                rospy.loginfo("finish the work")
                break
            # acquire the next point  locations
            #location = i+1 #locations[i]
 
           
            # update the position
            if initial_pose.header.stamp == "":  
                #calculate the distance
                distance = sqrt(pow(locations[location].position.x -
                                    locations[last_location].position.x, 2) +  
                                pow(locations[location].position.y -  
                                    locations[last_location].position.y, 2))  
            else:  
                rospy.loginfo("Updating current pose.")  
                distance = sqrt(pow(locations[location].position.x -  
                                    initial_pose.pose.pose.position.x, 2) +  
                                pow(locations[location].position.y -  
                                    initial_pose.pose.pose.position.y, 2))  
                #initial_pose.header.stamp = ""  
 
            # calculate the distance  
            last_location = location   
            # add one
            if i<length-1 and symbol==0:
                i += 1               
            else:
                i=i-1
                symbol = 1
            n_goals += 1  
            # set next position
            self.goal = MoveBaseGoal()  
            self.goal.target_pose.pose = locations[location]  
            self.goal.target_pose.header.frame_id = 'map'  
            self.goal.target_pose.header.stamp = rospy.Time.now()  
 
            # make user know the next position
            rospy.loginfo("Going to: " + str(location))  
 
            # go to the next position
            self.move_base.send_goal(self.goal)  
 
            # limit five minutes
            finished_within_time = self.move_base.wait_for_result(rospy.Duration(3000)) #300s  
 
            # check whether success
            if not finished_within_time:  #if it did not finish in five minutes, delete it
                self.move_base.cancel_goal()
                rospy.loginfo("Timed out achieving goal")
            else:  
                state = self.move_base.get_state()
                if state == GoalStatus.SUCCEEDED:  
                    rospy.loginfo("Goal succeeded!")  
                    n_successes += 1  
                    distance_traveled += distance  
                    rospy.loginfo("State:" + str(state))  
                else:  
                    rospy.loginfo("Goal failed with error code: " + str(goal_states[state]))  #send error
 
            # all the run time
            running_time = rospy.Time.now() - start_time  
            running_time = running_time.secs / 60.0  
 
            # send all message
            rospy.loginfo("Success so far: " + str(n_successes) + "/" +  
                          str(n_goals) + " = " +  
                          str(100 * n_successes/n_goals) + "%")  
 
            rospy.loginfo("Running time: " + str(trunc(running_time, 1)) +  
                          " min Distance: " + str(trunc(distance_traveled, 1)) + " m")  
 
            rospy.sleep(self.rest_time)  """

    def update_initial_pose(self, initial_pose):
        self.initial_pose = initial_pose

    def shutdown(self):
        rospy.loginfo("Stopping the robot...")
        self.move_base.cancel_goal()
        rospy.sleep(2)
        self.cmd_vel_pub.publish(Twist())
        rospy.sleep(1)


def trunc(f, n):
    slen = len('%.*f' % (n, f))

    return float(str(f)[:slen])


if __name__ == '__main__':
    try:
        p = 0
        length = 0
        rospy.loginfo("main")
        subscribe_data()
        # global F7
        # F7 = 1
        # global location
        NavTest()
    except rospy.ROSInterruptException:
        rospy.loginfo("Random navigation finished.")
