import math
import os
import csv
import yaml
from dataclasses import dataclass
from typing import List, Tuple

import numpy as np

GridCell = Tuple[int, int]


@dataclass
class Mission:
    pickup: GridCell
    dropoff: GridCell
    label: str = 'delivery_001'


def load_yaml(path):
    with open(path, 'r') as f:
        return yaml.safe_load(f)


def load_grid_map(path):
    rows = []
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                rows.append([int(v) for v in line.split(',')])
    return np.array(rows, dtype=np.int8)


def world_to_grid(x, y, resolution):
    return int(round(y / resolution)), int(round(x / resolution))


def grid_to_world(row, col, resolution):
    return float(col * resolution), float(row * resolution)


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def read_csv_points(path):
    points = []
    if not os.path.exists(path):
        return points
    with open(path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                points.append((float(row['x']), float(row['y']), float(row.get('theta', 0.0))))
            except (KeyError, ValueError):
                continue
    return points
