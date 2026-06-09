#!/usr/bin/env python3
"""Create a GitHub-friendly mission plot from the demo maze and trajectory.

Run from the repository root after cloning, or after a mission run if you want
it to use benchmark_outputs/mission_trace.csv instead of the packaged demo path.
"""
from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESOLUTION = 0.2
MAP_FILE = ROOT / 'maps' / 'maze_barn_hard.csv'
DEMO_TRAJECTORY = ROOT / 'datasets' / 'demo_trajectory.csv'
MISSION_TRACE = ROOT / 'benchmark_outputs' / 'mission_trace.csv'
OUT_FILE = ROOT / 'figures' / 'mission_example.png'

MISSIONS = [
    ('Atrium', (0.4, 0.4), 'Loading dock', (12.4, 8.2)),
    ('Loading dock', (12.4, 8.2), 'Lab storage', (2.2, 6.8)),
    ('Lab storage', (2.2, 6.8), 'Server room', (10.6, 2.4)),
]


def load_map(path):
    rows = []
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                rows.append([int(x) for x in line.split(',')])
    return np.array(rows)


def load_xy(path):
    xs, ys = [], []
    if not path.exists():
        return xs, ys
    with open(path, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                xs.append(float(row['x']))
                ys.append(float(row['y']))
            except (KeyError, ValueError):
                pass
    return xs, ys


def main():
    grid = load_map(MAP_FILE)
    xs, ys = load_xy(MISSION_TRACE if MISSION_TRACE.exists() else DEMO_TRAJECTORY)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    height, width = grid.shape
    extent = [0, width * RESOLUTION, height * RESOLUTION, 0]

    plt.figure(figsize=(11, 7), dpi=180)
    plt.imshow(grid, cmap='Greys', origin='upper', extent=extent, alpha=0.88)

    if xs and ys:
        plt.plot(xs, ys, linewidth=2.2, label='Robot trajectory')
        plt.scatter(xs[0], ys[0], s=70, marker='o', label='Start')
        plt.scatter(xs[-1], ys[-1], s=90, marker='*', label='Latest position')

    for i, (_, pickup, _, dropoff) in enumerate(MISSIONS):
        plt.scatter([pickup[0]], [pickup[1]], s=70, marker='s')
        plt.scatter([dropoff[0]], [dropoff[1]], s=85, marker='D')
        plt.text(pickup[0] + 0.12, pickup[1] + 0.12, f'P{i+1}', fontsize=9)
        plt.text(dropoff[0] + 0.12, dropoff[1] + 0.12, f'D{i+1}', fontsize=9)

    plt.title('Autonomous Delivery Mission on a Hard Maze Benchmark')
    plt.xlabel('x position [m]')
    plt.ylabel('y position [m]')
    plt.grid(alpha=0.25)
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(OUT_FILE)
    print(f'Saved {OUT_FILE}')


if __name__ == '__main__':
    main()
