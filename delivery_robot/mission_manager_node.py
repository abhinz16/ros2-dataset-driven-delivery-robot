import os
import json

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from ament_index_python.packages import get_package_share_directory

from .common import load_yaml


class MissionManager(Node):
    def __init__(self):
        super().__init__('mission_manager')
        pkg = get_package_share_directory('delivery_robot')
        self.declare_parameter('config_file', os.path.join(pkg, 'config', 'benchmark.yaml'))
        self.cfg = load_yaml(self.get_parameter('config_file').value)
        self.pub = self.create_publisher(String, '/delivery/mission', 10)
        self.index = 0
        manager_cfg = self.cfg.get('mission_manager', {})
        self.repeat = bool(manager_cfg.get('repeat', True))
        period = float(manager_cfg.get('publish_period_sec', 18.0))
        self.create_timer(period, self.publish_next)
        self.create_timer(1.0, self.publish_first_once)
        self.first_sent = False
        self.get_logger().info('Mission manager ready')

    def publish_first_once(self):
        if not self.first_sent:
            self.publish_next()
            self.first_sent = True

    def publish_next(self):
        missions = self.cfg.get('missions', [])
        if not missions:
            self.get_logger().warn('No missions configured')
            return
        if self.index >= len(missions):
            if not self.repeat:
                return
            self.index = 0
        mission = missions[self.index]
        msg = String()
        msg.data = json.dumps({'id': self.index, **mission})
        self.pub.publish(msg)
        self.get_logger().info(f"Published mission {self.index}: {mission['name']}")
        self.index += 1


def main(args=None):
    rclpy.init(args=args)
    node = MissionManager()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
