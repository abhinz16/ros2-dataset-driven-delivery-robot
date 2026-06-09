import os
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Point
from nav_msgs.msg import OccupancyGrid, Odometry
from visualization_msgs.msg import Marker, MarkerArray
from ament_index_python.packages import get_package_share_directory

from .common import load_yaml, load_grid_map, read_csv_points


class DatasetPublisher(Node):
    def __init__(self):
        super().__init__('dataset_publisher')
        pkg = get_package_share_directory('delivery_robot')
        self.declare_parameter('config_file', os.path.join(pkg, 'config', 'benchmark.yaml'))
        cfg = load_yaml(self.get_parameter('config_file').value)
        self.cfg = cfg
        map_path = os.path.join(pkg, cfg['map']['file'])
        self.grid = load_grid_map(map_path)
        self.resolution = float(cfg['map']['resolution'])
        dataset_path = os.path.join(pkg, cfg['dataset']['trajectory_file'])
        self.trajectory = read_csv_points(dataset_path)
        if not self.trajectory:
            self.trajectory = [(0.5 + 0.05 * i, 0.5, 0.0) for i in range(100)]
        self.index = 0

        self.map_pub = self.create_publisher(OccupancyGrid, '/delivery/map', 1)
        self.odom_pub = self.create_publisher(Odometry, '/delivery/dataset_odom', 10)
        self.marker_pub = self.create_publisher(MarkerArray, '/delivery/dataset_markers', 1)
        self.create_timer(1.0, self.publish_map)
        self.create_timer(0.1, self.publish_odom)
        self.create_timer(1.0, self.publish_markers)
        self.get_logger().info('Dataset publisher started')

    def publish_map(self):
        msg = OccupancyGrid()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.info.resolution = self.resolution
        msg.info.width = int(self.grid.shape[1])
        msg.info.height = int(self.grid.shape[0])
        msg.info.origin.position.x = 0.0
        msg.info.origin.position.y = 0.0
        msg.data = [100 if v else 0 for v in self.grid.flatten().tolist()]
        self.map_pub.publish(msg)

    def publish_odom(self):
        x, y, theta = self.trajectory[self.index % len(self.trajectory)]
        self.index += 1
        msg = Odometry()
        msg.header.frame_id = 'map'
        msg.child_frame_id = 'base_link'
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.pose.pose.position.x = x
        msg.pose.pose.position.y = y
        msg.pose.pose.orientation.z = math.sin(theta / 2.0)
        msg.pose.pose.orientation.w = math.cos(theta / 2.0)
        self.odom_pub.publish(msg)

    def publish_markers(self):
        arr = MarkerArray()
        for i, item in enumerate(self.cfg['missions']):
            for role, color in [('pickup', (0.0, 0.9, 1.0)), ('dropoff', (0.1, 1.0, 0.2))]:
                marker = Marker()
                marker.header.frame_id = 'map'
                marker.header.stamp = self.get_clock().now().to_msg()
                marker.ns = role
                marker.id = i * 2 + (0 if role == 'pickup' else 1)
                marker.type = Marker.CYLINDER
                marker.action = Marker.ADD
                marker.pose.position.x = float(item[role][0])
                marker.pose.position.y = float(item[role][1])
                marker.pose.position.z = 0.1
                marker.scale.x = 0.35
                marker.scale.y = 0.35
                marker.scale.z = 0.2
                marker.color.r, marker.color.g, marker.color.b = color
                marker.color.a = 0.85
                arr.markers.append(marker)
        self.marker_pub.publish(arr)


def main(args=None):
    rclpy.init(args=args)
    node = DatasetPublisher()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
