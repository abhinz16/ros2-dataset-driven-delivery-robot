#!/usr/bin/env python3
"""Extract simple x/y/theta trajectories from OpenLORIS-style text or CSV files.

OpenLORIS package layouts vary by scene and release. This script searches for
small text/CSV trajectory files and writes a normalized trajectory CSV:

    x, y, theta

If no suitable file is found, it exits with a clear message instead of silently
making fake data.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
from pathlib import Path

import numpy as np
from tqdm import tqdm

NUMBER_RE = re.compile(r"[-+]?\d*\.\d+|[-+]?\d+")


def numeric_rows(path: Path, max_rows: int) -> list[list[float]]:
    rows: list[list[float]] = []
    try:
        text = path.read_text(errors="ignore")
    except Exception:
        return rows
    for line in text.splitlines():
        vals = [float(x) for x in NUMBER_RE.findall(line)]
        if len(vals) >= 4:
            rows.append(vals)
        if len(rows) >= max_rows:
            break
    return rows


def score_rows(rows: list[list[float]]) -> float:
    if len(rows) < 20:
        return 0.0
    arr = np.array(rows, dtype=float)
    # Prefer files with columns that vary like positions.
    spread = np.nanstd(arr[:, 1:4], axis=0).sum()
    return float(len(rows) * max(spread, 0.001))


def choose_file(root: Path, max_rows: int) -> tuple[Path, list[list[float]]] | None:
    candidates = []
    for pattern in ("*.csv", "*.txt", "*.log"):
        candidates.extend(root.rglob(pattern))
    best = None
    best_score = 0.0
    for path in tqdm(candidates, desc="Scanning OpenLORIS text files", unit="file"):
        rows = numeric_rows(path, max_rows)
        s = score_rows(rows)
        if s > best_score:
            best = (path, rows)
            best_score = s
    return best


def write_trajectory(rows: list[list[float]], out_path: Path) -> None:
    arr = np.array(rows, dtype=float)
    # Common pose format is timestamp x y z qx qy qz qw. Fall back to columns 1,2.
    x = arr[:, 1]
    y = arr[:, 2]
    x = x - x[0]
    y = y - y[0]
    theta = np.zeros_like(x)
    if len(x) > 1:
        dx = np.gradient(x)
        dy = np.gradient(y)
        theta = np.arctan2(dy, dx)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x", "y", "theta"])
        for a, b, c in zip(x, y, theta):
            if math.isfinite(a) and math.isfinite(b) and math.isfinite(c):
                writer.writerow([float(a), float(b), float(c)])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="datasets/raw/openloris")
    parser.add_argument("--output", default="datasets/openloris_trajectory.csv")
    parser.add_argument("--max-rows", type=int, default=5000)
    args = parser.parse_args()

    root = Path(args.input).expanduser().resolve()
    if not root.exists():
        raise SystemExit(f"OpenLORIS folder not found: {root}")
    chosen = choose_file(root, args.max_rows)
    if chosen is None:
        raise SystemExit("No usable OpenLORIS text/CSV trajectory file found.")
    path, rows = chosen
    write_trajectory(rows, Path(args.output).expanduser().resolve())
    print(f"Prepared trajectory from {path}")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
