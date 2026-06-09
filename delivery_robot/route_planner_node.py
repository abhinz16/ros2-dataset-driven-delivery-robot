import os
import json

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from nav_msgs.msg import Path, OccupancyGrid
from geometry_msgs.msg import PoseStamped
from ament_index_python.packages import get_package_share_directory

from .common import load_yaml, world_to_grid, grid_to_world
from .astar import plan_path


class RoutePlanner(Node):
    def __init__(self):
        super().__init__('route_planner')
        pkg = get_package_share_directory('delivery_robot')
        self.declare_parameter('config_file', os.path.join(pkg, 'config', 'benchmark.yaml'))
        self.cfg = load_yaml(self.get_parameter('config_file').value)
        self.grid = None
        self.resolution = float(self.cfg['map']['resolution'])
        self.create_subscription(OccupancyGrid, '/delivery/map', self.map_callback, 1)
        self.create_subscription(String, '/delivery/mission', self.mission_callback, 10)
        self.path_pub = self.create_publisher(Path, '/delivery/planned_path', 10)
        self.get_logger().info('Route planner ready')

    def map_callback(self, msg):
        import numpy as np
        data = np.array(msg.data, dtype=np.int16).reshape((msg.info.height, msg.info.width))
        self.grid = (data > 50).astype(np.int8)
        self.resolution = msg.info.resolution

    def mission_callback(self, msg):
        if self.grid is None:
            self.get_logger().warn('Mission received before map was available')
            return
        mission = json.loads(msg.data)
        pickup = mission['pickup']
        dropoff = mission['dropoff']
        start = world_to_grid(float(pickup[0]), float(pickup[1]), self.resolution)
        goal = world_to_grid(float(dropoff[0]), float(dropoff[1]), self.resolution)
        cells = plan_path(self.grid, start, goal)
        path_msg = Path()
        path_msg.header.frame_id = 'map'
        path_msg.header.stamp = self.get_clock().now().to_msg()
        for row, col in cells:
            pose = PoseStamped()
            pose.header = path_msg.header
            x, y = grid_to_world(row, col, self.resolution)
            pose.pose.position.x = x
            pose.pose.position.y = y
            pose.pose.orientation.w = 1.0
            path_msg.poses.append(pose)
        self.path_pub.publish(path_msg)
        self.get_logger().info(f'Planned path with {len(cells)} waypoints')


def main(args=None):
    rclpy.init(args=args)
    node = RoutePlanner()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
