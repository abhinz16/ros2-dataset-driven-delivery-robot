import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Path, Odometry
from std_msgs.msg import Bool


class DeliveryController(Node):
    def __init__(self):
        super().__init__('delivery_controller')
        self.path = []
        self.pose = None
        self.blocked = False
        self.next_waypoint = 0
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Path, '/delivery/planned_path', self.path_callback, 10)
        self.create_subscription(Odometry, '/delivery/estimated_odom', self.odom_callback, 10)
        self.create_subscription(Bool, '/delivery/path_blocked', self.block_callback, 10)
        self.create_timer(0.1, self.control_step)
        self.get_logger().info('Delivery controller ready')

    def path_callback(self, msg):
        self.path = [(p.pose.position.x, p.pose.position.y) for p in msg.poses]
        self.next_waypoint = 0
        self.get_logger().info(f'Received path with {len(self.path)} waypoints')

    def odom_callback(self, msg):
        self.pose = (msg.pose.pose.position.x, msg.pose.pose.position.y)

    def block_callback(self, msg):
        self.blocked = msg.data

    def control_step(self):
        cmd = Twist()
        if self.blocked or self.pose is None or not self.path:
            self.cmd_pub.publish(cmd)
            return
        if self.next_waypoint >= len(self.path):
            self.cmd_pub.publish(cmd)
            return
        x, y = self.pose
        tx, ty = self.path[self.next_waypoint]
        dist = math.hypot(tx - x, ty - y)
        if dist < 0.25:
            self.next_waypoint += 1
            return
        cmd.linear.x = min(0.6, 0.8 * dist)
        cmd.angular.z = math.atan2(ty - y, tx - x)
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = DeliveryController()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
