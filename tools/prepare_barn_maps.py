#!/usr/bin/env python3
"""Convert BARN occupancy maps into simple CSV maps used by this package."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image
from tqdm import tqdm


def pgm_to_binary_grid(path: Path, threshold: int) -> np.ndarray:
    img = Image.open(path).convert("L")
    arr = np.array(img)
    # ROS maps often use dark pixels for occupied cells.
    return (arr < threshold).astype(int)


def write_csv(grid: np.ndarray, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(grid.tolist())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="datasets/raw/barn", help="BARN dataset folder.")
    parser.add_argument("--output", default="maps/barn_prepared", help="Output folder for CSV maps.")
    parser.add_argument("--max-maps", type=int, default=25)
    parser.add_argument("--threshold", type=int, default=220)
    args = parser.parse_args()

    src = Path(args.input).expanduser().resolve()
    dst = Path(args.output).expanduser().resolve()
    pgms = sorted(src.rglob("*.pgm"))[: args.max_maps]
    if not pgms:
        raise SystemExit(f"No .pgm files found under {src}. Run tools/download_datasets.py --barn first.")

    for pgm in tqdm(pgms, desc="Preparing BARN maps", unit="map"):
        grid = pgm_to_binary_grid(pgm, args.threshold)
        write_csv(grid, dst / f"{pgm.stem}.csv")

    print(f"Prepared {len(pgms)} BARN CSV map(s) in {dst}")


if __name__ == "__main__":
    main()
