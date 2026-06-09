#!/usr/bin/env python3
"""Prepare MIT Stata occupancy maps for the delivery benchmark.

This converts downloaded PGM floor maps into the same simple CSV occupancy-grid
format used by the ROS 2 demo map.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image
from tqdm import tqdm


def convert_one(pgm: Path, out_dir: Path, threshold: int) -> None:
    img = Image.open(pgm).convert("L")
    arr = np.array(img)
    grid = (arr < threshold).astype(int)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / f"{pgm.stem}.csv", "w", newline="") as f:
        csv.writer(f).writerows(grid.tolist())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="datasets/raw/mit_stata/occupancy_maps")
    parser.add_argument("--output", default="maps/mit_stata_prepared")
    parser.add_argument("--threshold", type=int, default=220)
    args = parser.parse_args()

    src = Path(args.input).expanduser().resolve()
    dst = Path(args.output).expanduser().resolve()
    pgms = sorted(src.rglob("*.pgm"))
    if not pgms:
        raise SystemExit(f"No MIT Stata PGM maps found under {src}. Run tools/download_datasets.py --mit-stata-maps first.")

    for pgm in tqdm(pgms, desc="Preparing MIT Stata maps", unit="map"):
        convert_one(pgm, dst, args.threshold)
    print(f"Prepared {len(pgms)} MIT Stata map(s) in {dst}")


if __name__ == "__main__":
    main()
