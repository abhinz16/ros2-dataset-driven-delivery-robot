from setuptools import setup, find_packages
from glob import glob
import os

package_name = 'delivery_robot'


def files_only(pattern):
    """Return only regular files, not directories.

    Empty dataset folders are kept in the source tree as placeholders, but
    setuptools cannot install a directory through data_files. This helper keeps
    colcon from trying to copy folders such as datasets/openloris as files.
    """
    return [path for path in glob(pattern) if os.path.isfile(path)]


setup(
    name=package_name,
    version='0.1.3',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml', 'requirements_dataset_tools.txt']),
        (os.path.join('share', package_name, 'launch'), files_only('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), files_only('config/*.yaml')),
        (os.path.join('share', package_name, 'maps'), files_only('maps/*')),
        (os.path.join('share', package_name, 'datasets'), files_only('datasets/*')),
        (os.path.join('share', package_name, 'tools'), files_only('tools/*')),
        (os.path.join('share', package_name, 'rviz'), files_only('rviz/*.rviz')),
        (os.path.join('share', package_name, 'figures'), files_only('figures/*')),
    ],
    install_requires=['setuptools', 'numpy', 'pyyaml'],
    zip_safe=True,
    maintainer='Abhinav Abraham',
    maintainer_email='abhinavka16@gmail.com',
    description='Dataset-driven autonomous delivery robot benchmark for ROS 2 Jazzy.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'dataset_publisher = delivery_robot.dataset_publisher_node:main',
            'mission_manager = delivery_robot.mission_manager_node:main',
            'route_planner = delivery_robot.route_planner_node:main',
            'delivery_controller = delivery_robot.delivery_controller_node:main',
            'state_estimator = delivery_robot.state_estimator_node:main',
            'obstacle_monitor = delivery_robot.obstacle_monitor_node:main',
            'mission_logger = delivery_robot.mission_logger_node:main',
        ],
    },
)
