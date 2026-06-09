import numpy as np

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


class StateEstimator(Node):
    def __init__(self):
        super().__init__('state_estimator')
        self.alpha = 0.25
        self.state = None
        self.tf_broadcaster = TransformBroadcaster(self)
        self.pub = self.create_publisher(Odometry, '/delivery/estimated_odom', 10)
        self.create_subscription(Odometry, '/delivery/dataset_odom', self.odom_callback, 10)
        self.get_logger().info('State estimator ready')

    def odom_callback(self, msg):
        z = np.array([msg.pose.pose.position.x, msg.pose.pose.position.y], dtype=float)
        if self.state is None:
            self.state = z
        else:
            self.state = self.alpha * z + (1.0 - self.alpha) * self.state

        out = Odometry()
        out.header = msg.header
        out.header.frame_id = 'map'
        out.child_frame_id = 'base_link'
        out.pose.pose = msg.pose.pose
        out.pose.pose.position.x = float(self.state[0])
        out.pose.pose.position.y = float(self.state[1])
        out.twist.twist = msg.twist.twist
        self.pub.publish(out)

        tf_msg = TransformStamped()
        tf_msg.header.stamp = out.header.stamp
        tf_msg.header.frame_id = 'map'
        tf_msg.child_frame_id = 'base_link'
        tf_msg.transform.translation.x = out.pose.pose.position.x
        tf_msg.transform.translation.y = out.pose.pose.position.y
        tf_msg.transform.translation.z = out.pose.pose.position.z
        tf_msg.transform.rotation = out.pose.pose.orientation
        self.tf_broadcaster.sendTransform(tf_msg)


def main(args=None):
    rclpy.init(args=args)
    node = StateEstimator()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
