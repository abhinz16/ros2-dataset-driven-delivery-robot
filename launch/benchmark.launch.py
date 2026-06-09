from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    pkg = get_package_share_directory('delivery_robot')
    default_config = os.path.join(pkg, 'config', 'benchmark.yaml')
    config_file = LaunchConfiguration('config_file')

    return LaunchDescription([
        DeclareLaunchArgument('config_file', default_value=default_config),

        Node(package='delivery_robot', executable='dataset_publisher', name='dataset_publisher', output='screen', parameters=[{'config_file': config_file}]),
        Node(package='delivery_robot', executable='mission_manager', name='mission_manager', output='screen', parameters=[{'config_file': config_file}]),
        Node(package='delivery_robot', executable='route_planner', name='route_planner', output='screen', parameters=[{'config_file': config_file}]),
        Node(package='delivery_robot', executable='state_estimator', name='state_estimator', output='screen'),
        Node(package='delivery_robot', executable='obstacle_monitor', name='obstacle_monitor', output='screen'),
        Node(package='delivery_robot', executable='delivery_controller', name='delivery_controller', output='screen'),
        Node(package='delivery_robot', executable='mission_logger', name='mission_logger', output='screen'),
    ])
