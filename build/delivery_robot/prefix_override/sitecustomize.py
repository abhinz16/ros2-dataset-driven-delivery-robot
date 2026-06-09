import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/abhi/Documents/ros2_jazzy_delivery_robot_dataset_tools_verified/ros2_jazzy_delivery_robot/install/delivery_robot'
