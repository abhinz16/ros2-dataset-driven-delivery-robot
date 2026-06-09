# Dataset-Driven ROS 2 Autonomous Delivery Robot Benchmark

![System Overview](system_overview.png)

## Overview

This project provides a ROS 2 Jazzy benchmark for evaluating autonomous delivery robot workflows using real-world robotics datasets and structured delivery missions.

The framework combines OpenLORIS trajectories, MIT Stata navigation environments, and BARN obstacle-rich maps with a modular ROS 2 architecture consisting of route planning, state estimation, obstacle monitoring, mission management, and benchmark logging components.

The goal is to provide a reproducible platform for evaluating navigation algorithms under realistic conditions rather than relying exclusively on synthetic environments.

## Architecture

The system consists of:

* Dataset Publisher
* Mission Manager
* Route Planner
* Delivery Controller
* State Estimator
* Obstacle Monitor
* Mission Logger

The benchmark supports delivery-style missions involving pickup points, drop-off points, obstacle avoidance, route planning, and performance evaluation.

## Key Features

* ROS 2 Jazzy support
* A* route planning
* Occupancy-grid navigation
* Delivery mission generation
* State estimation and TF publishing
* Obstacle monitoring
* RViz visualization
* Dataset preparation tools
* Benchmark logging
* OpenLORIS integration
* MIT Stata integration
* BARN integration

## Tested Environment

| Component | Version |
| --------- | ------- |
| Ubuntu    | 24.04   |
| ROS 2     | Jazzy   |
| Python    | 3.12    |

## Quick Start

Install ROS 2 Jazzy:

```bash
sudo apt update
sudo apt install ros-jazzy-desktop python3-colcon-common-extensions
```

Build:

```bash
mkdir -p ~/ros2_ws/src

cd ~/ros2_ws/src
git clone <repository-url>

cd ~/ros2_ws

colcon build --symlink-install

source install/setup.bash
```

Run:

```bash
ros2 launch delivery_robot benchmark.launch.py
```

## RViz Visualization

Launch RViz:

```bash
rviz2
```

Fixed Frame:

```text
map
```

Useful topics:

```text
/delivery/map
/delivery/planned_path
/delivery/dataset_odom
/delivery/estimated_odom
/delivery/dataset_markers
```

## Supported Datasets

| Dataset   | Purpose                           |
| --------- | --------------------------------- |
| OpenLORIS | Indoor robot trajectories         |
| MIT Stata | Indoor navigation maps            |
| BARN      | Cluttered navigation environments |

## Dataset Preparation

Install dataset utilities:

```bash
pip install -r requirements_dataset_tools.txt
```

Download and prepare BARN:

```bash
python3 tools/download_datasets.py --barn
python3 tools/prepare_barn_maps.py
python3 tools/verify_datasets.py
```

Download and prepare MIT Stata:

```bash
python3 tools/download_datasets.py --mit-stata-maps
python3 tools/prepare_mit_stata.py
```

Download and prepare OpenLORIS:

```bash
python3 tools/download_datasets.py --openloris
python3 tools/prepare_openloris.py
```

## Benchmark Outputs

Generated files:

```text
benchmark_outputs/
└── mission_trace.csv

figures/
└── mission_example.png
```

Metrics include:

* Mission completion rate
* Path length
* Obstacle encounters
* Replanning events
* Navigation efficiency

## Troubleshooting

### RViz reports "Frame [map] does not exist"

Verify:

```bash
ros2 topic list
ros2 topic echo /tf
```

Ensure the state estimator is publishing TF.

### ros2 command not found

Source ROS:

```bash
source /opt/ros/jazzy/setup.bash
```

### Package not found

Rebuild:

```bash
colcon build --symlink-install
source install/setup.bash
```

## Future Work

* Gazebo integration
* TurtleBot3 deployment
* Dynamic obstacle simulation
* Multi-robot delivery missions
* SLAM-based navigation
