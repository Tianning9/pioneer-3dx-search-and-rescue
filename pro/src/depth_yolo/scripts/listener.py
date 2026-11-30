#!/usr/bin/env python

import numpy as np
import rospy
from std_msgs.msg import String
from geometry_msgs.msg import Point32
from common_msgs.msg import objLocation
from common_msgs.msg import objG
from std_msgs.msg import Float32MultiArray
import sys
import tf
import math
import numpy as np
import tf
pub = rospy.Publisher("/objG",objG,queue_size=10)
trans = None
rot = None
preObjListO = []
preTO = []

    
def track(xyWCurrent):
    if len(xyWCurrent)==0:
        print("no people!!!")
        return
    print("tracking")

    global preObjListO
    global preTO
    laterAppend = []
    disThreshold = 4
    currObjList = xyWCurrent
    dist = 0

    # calculate currObj and preObj pixel distance
    print("CurrenObjList Shape:",currObjList.shape,preObjListO)
    try:
        dist = np.squeeze((currObjList[:,np.newaxis] - np.array(preObjListO)[np.newaxis,:])**2)
    except:
        print("preObjList empty!")
        for i in currObjList:
            preObjListO.append([i[0],i[1]])
        return
    # if len()
    try:
        j=0
        for i in dist:
            try:
                if(min(i)<disThreshold):
                    j+=1
                    continue
                else:
                    laterAppend.append([currObjList[j,0],currObjList[j,1]])
                    # j+=1
            except:
                if(i < disThreshold):
                    pass
                else:
                    laterAppend.append([currObjList[j,0],currObjList[j,1]])
                    # j+=1
            j+=1
         
    except:
        try:
            if(dist < disThreshold):
                pass
            else:
                laterAppend.append([currObjList[0,0],currObjList[0,1]])
        except:
            pass 
    # if len(laterAppend)==0:

    for i in laterAppend:
        preObjListO.append(i)
    for i in preObjListO:
        print(i)
    #print("total people num {}".format(len(preObjListO)))
   
    msg=objG()
    if (len(preObjListO)==1):
        msg.x.append(preObjListO[0][0])
        msg.y.append(preObjListO[0][1])
        msg.id.append(0)
    elif (len(preObjListO)==0):
        return
    else:
        for idx,d in enumerate(preObjListO):
            msg.x.append(d[0])
            msg.y.append(d[1])
            msg.id.append(idx)
    print("preobjlisto",preObjListO)
    #pub.publish(msg)
    # Create the publisher for the first array
    pub1 = rospy.Publisher('array1', Float32MultiArray, queue_size=10)

    # Create the publisher for the second array
    pub2 = rospy.Publisher('array2', Float32MultiArray, queue_size=10)

    # Create the ROS rate object
    rate = rospy.Rate(10)  # 10hz

    # Create the arrays
    array1 = Float32MultiArray()
    array2 = Float32MultiArray()
    array1.data = msg.x
    array2.data = msg.y
    while not rospy.is_shutdown():
        # Publish the arrays
        pub1.publish(array1)
        pub2.publish(array2)

        # Sleep for the remaining time until the next iteration
        rate.sleep()
def callback(data):
    global preObjListO
    global preTO
    if(len(data.x)==0):
        print("len data.x == 0")
        return
    else:
        print(len(data.x))
    msg=objG()
    npdata = np.zeros((len(data.x),2))
    # currT = []
    # Define the object location in the local frame
    idx = 0
    for x,y,z in zip(data.x,data.y,data.z):
        xo,yo,zo = x,y,z
        xtrans, ytrans = trans[0],trans[1]
        theta = rot[-1]
        #print("received x:{} y:{} theta:{}".format(x,y,theta))
        # Construct the transformation matrix
        R = np.array([[np.cos(theta), -np.sin(theta)],
                  [np.sin(theta), np.cos(theta)]])
        T = np.array([[xtrans], [xtrans]])
        M = np.vstack((np.hstack((R, T)), np.array([0, 0, 1])))

        # Convert object location from local frame to world frame
        object_local = np.array([[xo], [yo], [1]])
        object_world = np.dot(M, object_local)
        npdata[idx][0] = object_world[0][0]
        npdata[idx][1] = object_world[1][0]
        # currT.append(to)
        #print("Object location in world frame: ({}, {})".format(object_world[0][0], object_world[1][0]))
        idx += 1
    track(npdata)
    # sendObjList,sendCurrT,preObjListO,preTO = track(npdata)
    # for idx,d in enumerate(sendObjList):
    #     msg.x.append(d[0])
    #     msg.y.append(d[1])
    #     msg.id.append(currT[idx])
    # pub.publish(msg)
   


    #print("received",xo,yo,zo,t)
def listener():
    rospy.init_node('listener', anonymous=True)
    global trans
    global rot
    rospy.Subscriber('/objInfo', objLocation, callback)
   
    listener_tf = tf.TransformListener()
    rate=rospy.Rate(1)

    while not rospy.is_shutdown():
        try:
            trans, rot = listener_tf.lookupTransform("odom","base_link",rospy.Time(0))

        except:
            print("no transformer")
        rate.sleep()
    # rospy.spin()
 
if __name__ == '__main__':
    listener()


