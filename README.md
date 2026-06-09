# Dataset-Driven ROS 2 Autonomous Delivery Robot Benchmark

![System overview](figures/system_overview.png)

This package is a ROS 2 Jazzy benchmark for a small autonomous delivery robot. It combines a map publisher, dataset-style odometry stream, delivery missions, A* route planning, obstacle checking, state estimation, TF publishing, and mission logging.

The included demo is intentionally maze-like instead of a straight corridor. It has narrow passages, obstacle islands, dead ends, and multiple pickup/drop-off missions so the robot trajectory is visually useful in RViz and in generated result plots.

![Mission example](figures/mission_example.png)

## Features

- ROS 2 Jazzy Python package
- Occupancy grid map publisher
- Dataset-style odometry publisher
- Repeating delivery mission manager
- A* global route planner
- Delivery controller publishing `/cmd_vel`
- State estimator publishing `/delivery/estimated_odom`
- TF publishing from `map` to `base_link`
- Obstacle monitor
- Mission logger
- RViz configuration
- Hard maze/BARN-style demo map
- Dataset download and preparation tools for BARN, MIT Stata, and OpenLORIS

## Package layout

```text
delivery_robot/
├── delivery_robot/
│   ├── dataset_publisher_node.py
│   ├── mission_manager_node.py
│   ├── route_planner_node.py
│   ├── delivery_controller_node.py
│   ├── state_estimator_node.py
│   ├── obstacle_monitor_node.py
│   ├── mission_logger_node.py
│   ├── astar.py
│   └── common.py
├── launch/
│   └── benchmark.launch.py
├── config/
│   └── benchmark.yaml
├── maps/
│   ├── maze_barn_hard.csv
│   └── demo_barn_map.csv
├── datasets/
│   └── demo_trajectory.csv
├── tools/
│   ├── download_datasets.py
│   ├── verify_datasets.py
│   ├── prepare_barn_maps.py
│   ├── prepare_mit_stata.py
│   ├── prepare_openloris.py
│   └── plot_mission_example.py
├── rviz/
│   └── benchmark.rviz
├── figures/
│   ├── system_overview.png
│   └── mission_example.png
├── package.xml
├── setup.py
└── README.md
```

## Requirements

Ubuntu 24.04 with ROS 2 Jazzy.

```bash
sudo apt update
sudo apt install ros-jazzy-desktop python3-colcon-common-extensions
source /opt/ros/jazzy/setup.bash
```

Optional Python tools for dataset downloading and conversion:

```bash
python3 -m pip install -r requirements_dataset_tools.txt
```

## Build

Place the package inside a ROS 2 workspace:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
# extract or clone this repository here
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

## Run the benchmark

```bash
ros2 launch delivery_robot benchmark.launch.py
```

The launch file starts the dataset publisher, mission manager, route planner, state estimator, obstacle monitor, delivery controller, and mission logger.

## Visualize in RViz

In a second terminal:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
rviz2 -d ~/ros2_ws/install/delivery_robot/share/delivery_robot/rviz/benchmark.rviz
```

Set the fixed frame to:

```text
map
```

Useful topics:

```text
/delivery/map
/delivery/planned_path
/delivery/dataset_markers
/delivery/dataset_odom
/delivery/estimated_odom
/cmd_vel
```

The estimator publishes TF from `map` to `base_link`, so RViz should not need a separate static transform publisher.

## Dataset tools

The repository does not download large datasets during `colcon build`. Dataset downloads are handled separately through scripts under `tools/`.

### Install dataset-tool dependencies

```bash
python3 -m pip install -r requirements_dataset_tools.txt
```

### Download BARN

```bash
python3 tools/download_datasets.py --barn
python3 tools/prepare_barn_maps.py --max-maps 25
python3 tools/verify_datasets.py
```

Prepared BARN maps are written to:

```text
maps/barn_prepared/
```

### Download MIT Stata occupancy maps

```bash
python3 tools/download_datasets.py --mit-stata-maps
python3 tools/prepare_mit_stata.py
python3 tools/verify_datasets.py
```

Prepared MIT Stata maps are written to:

```text
maps/mit_stata_prepared/
```

### Download full MIT Stata logs

The full MIT Stata dataset is very large. Use this only if you have enough disk space:

```bash
python3 tools/download_datasets.py --mit-stata-full --yes
```

### Download OpenLORIS

For a lightweight metadata/ground-truth-oriented download:

```bash
python3 tools/download_datasets.py --openloris
python3 tools/prepare_openloris.py
python3 tools/verify_datasets.py
```

For the full OpenLORIS dataset:

```bash
python3 tools/download_datasets.py --openloris-full --yes
```

### Download all supported datasets

This can be extremely large:

```bash
python3 tools/download_datasets.py --all --yes
python3 tools/verify_datasets.py
```

## Switching maps or trajectories

After preparing a map or trajectory, update `config/benchmark.yaml`.

Example:

```yaml
map:
  file: maps/barn_prepared/world_0.csv
  resolution: 0.2

dataset:
  source: barn
  trajectory_file: datasets/demo_trajectory.csv
```

For OpenLORIS trajectory output:

```yaml
dataset:
  source: openloris
  trajectory_file: datasets/openloris_trajectory.csv
```

Then rebuild or source the workspace again if needed:

```bash
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch delivery_robot benchmark.launch.py
```

## Generate a mission figure

After running the benchmark:

```bash
cd ~/ros2_ws/src/ros2_jazzy_delivery_robot
python3 tools/plot_mission_example.py
```

The figure is saved to:

```text
figures/mission_example.png
```

If `benchmark_outputs/mission_trace.csv` exists, the script uses the logged robot trajectory. Otherwise it uses the packaged demo trajectory.

## Output files

Mission logs are written to:

```text
benchmark_outputs/mission_trace.csv
```

The CSV contains:

```text
time_sec, x, y, path_waypoints, path_blocked
```

## Dataset notes

- BARN provides 300 pre-generated navigation environments and ROS map-server-style assets for cluttered mobile robot navigation.
- MIT Stata provides indoor mobile robot data collected in the MIT Stata Center, including laser, odometry, IMU, and related data products.
- OpenLORIS-Scene provides service-robot-style visual, inertial, odometry, and ground-truth data for lifelong SLAM and indoor robot evaluation.

The included demo map remains useful when large datasets are not downloaded.
