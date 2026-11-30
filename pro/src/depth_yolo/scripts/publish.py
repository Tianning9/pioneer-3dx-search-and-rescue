#!/usr/bin/env python

import rospy
from std_msgs.msg import Float32MultiArray

def publish_data():
    # Initialize the node
    rospy.init_node('array_publisher', anonymous=True)

    # Create the publisher for the first array
    pub1 = rospy.Publisher('array1', Float32MultiArray, queue_size=10)

    # Create the publisher for the second array
    pub2 = rospy.Publisher('array2', Float32MultiArray, queue_size=10)

    # Create the ROS rate object
    rate = rospy.Rate(10)  # 10hz

    # Create the arrays
    array1 = Float32MultiArray()
    array2 = Float32MultiArray()

    # Populate the arrays with data
    array1.data = [0,3.0390]
    print(array1.data)
    array2.data = [0, -3.6598]

    while not rospy.is_shutdown():
        # Publish the arrays
        pub1.publish(array1)
        pub2.publish(array2)

        # Sleep for the remaining time until the next iteration
        rate.sleep()

if __name__ == '__main__':
    try:
        publish_data()
    except rospy.ROSInterruptException:
        pass

