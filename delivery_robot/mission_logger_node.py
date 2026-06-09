import csv
import os

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry, Path
from std_msgs.msg import Bool


class MissionLogger(Node):
    def __init__(self):
        super().__init__('mission_logger')
        self.declare_parameter('output_dir', 'benchmark_outputs')
        self.output_dir = self.get_parameter('output_dir').value
        os.makedirs(self.output_dir, exist_ok=True)
        self.path_len = 0
        self.blocked = False
        self.csv_path = os.path.join(self.output_dir, 'mission_trace.csv')
        self.file = open(self.csv_path, 'w', newline='')
        self.writer = csv.writer(self.file)
        self.writer.writerow(['time_sec', 'x', 'y', 'path_waypoints', 'path_blocked'])
        self.create_subscription(Odometry, '/delivery/estimated_odom', self.odom_callback, 10)
        self.create_subscription(Path, '/delivery/planned_path', self.path_callback, 10)
        self.create_subscription(Bool, '/delivery/path_blocked', self.block_callback, 10)
        self.get_logger().info(f'Mission logger writing to {self.csv_path}')

    def path_callback(self, msg):
        self.path_len = len(msg.poses)

    def block_callback(self, msg):
        self.blocked = msg.data

    def odom_callback(self, msg):
        t = self.get_clock().now().nanoseconds * 1e-9
        self.writer.writerow([t, msg.pose.pose.position.x, msg.pose.pose.position.y, self.path_len, int(self.blocked)])
        self.file.flush()

    def destroy_node(self):
        try:
            self.file.close()
        except Exception:
            pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = MissionLogger()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
