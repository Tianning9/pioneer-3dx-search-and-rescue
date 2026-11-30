#!/usr/bin/env python

import rospy
from std_msgs.msg import Float32MultiArray
import roslib
import actionlib
import sys
import tf
import numpy as np
from std_msgs.msg import Float32MultiArray
from std_msgs.msg import String
from geometry_msgs.msg import Point32
from actionlib_msgs.msg import *
from geometry_msgs.msg import Pose, PoseWithCovarianceStamped, Point, Quaternion, Twist
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from random import sample
from math import pow, sqrt

array1 =[]
array2 =[]
def callback_array1(data):
    # Callback function for array1 subscriber
    #rospy.loginfo(rospy.get_caller_id() + " Array1 data: %s", data.data)
    global array1
    array1=list(data.data)

def callback_array2(data):
    # Callback function for array2 subscriber
    #rospy.loginfo(rospy.get_caller_id() + " Array2 data: %s", data.data)
    global array2
    array2=list(data.data)
def use_data():
    global array1
    global array2
    print(array1)
    print(array2)
def subscribe_data():
    # Initialize the node
    #array1 = None
    # Create the subscribers for the two arrays
    rospy.Subscriber('array1', Float32MultiArray, callback_array1)
    
    rospy.Subscriber('array2', Float32MultiArray, callback_array2)
    use_data()
    # Spin the node
    #rospy.spin()
def trunc(f, n):
    slen = len('%.*f' % (n, f))
    return float(str(f)[:slen])
class NavTest():
    def __init__(self):
        length = len(array1)
        print("the number of people ",length)
        rospy.on_shutdown(self.shutdown)
        self.rest_time = rospy.get_param("~rest_time", 2)
        goal_states = ['PENDING', 'ACTIVE', 'PREEMPTED',
                       'SUCCEEDED', 'ABORTED', 'REJECTED',
                       'PREEMPTING', 'RECALLING', 'RECALLED',
                       'LOST']

        locations = dict()
        #print(length)
        number = 0
        while number < length:
            locations[number] = Pose(Point(array1[number], array2[number], 1), Quaternion(0.000, 0.000, 0.000, 1))
            number = number + 1
        print(locations)
        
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
            if n_goals == n_locations:  
                rospy.loginfo("finish the work")
                break
            # acquire the next point  locations
            location = i #locations[i]
            
           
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
 
            rospy.sleep(self.rest_time)
            
    def update_initial_pose(self, initial_pose):
        self.initial_pose = initial_pose

    def shutdown(self):
        rospy.loginfo("Stopping the robot...")
        self.move_base.cancel_goal()
        rospy.sleep(2)
        self.cmd_vel_pub.publish(Twist())
        rospy.sleep(1)
if __name__ == '__main__':
    try:
        rospy.init_node('array_subscriber', anonymous=True)
        num = 0
        while not rospy.is_shutdown():
            num = num+1
            subscribe_data()
            if num==2:
                print("Start")
                NavTest()
                break

            #print(num)
            rospy.sleep(1)
    except rospy.ROSInterruptException:
        pass

