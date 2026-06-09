import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid, Path
from std_msgs.msg import Bool


class ObstacleMonitor(Node):
    def __init__(self):
        super().__init__('obstacle_monitor')
        self.map = None
        self.width = 0
        self.height = 0
        self.resolution = 0.2
        self.block_pub = self.create_publisher(Bool, '/delivery/path_blocked', 10)
        self.create_subscription(OccupancyGrid, '/delivery/map', self.map_callback, 1)
        self.create_subscription(Path, '/delivery/planned_path', self.path_callback, 10)
        self.get_logger().info('Obstacle monitor ready')

    def map_callback(self, msg):
        import numpy as np
        self.width = msg.info.width
        self.height = msg.info.height
        self.resolution = msg.info.resolution
        self.map = np.array(msg.data, dtype=int).reshape((self.height, self.width))

    def path_callback(self, msg):
        out = Bool()
        out.data = False
        if self.map is None or self.resolution <= 0:
            self.block_pub.publish(out)
            return
        for pose in msg.poses:
            col = int(round(pose.pose.position.x / self.resolution))
            row = int(round(pose.pose.position.y / self.resolution))
            if 0 <= row < self.height and 0 <= col < self.width and self.map[row, col] > 50:
                out.data = True
                break
        self.block_pub.publish(out)


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleMonitor()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
