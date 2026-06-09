#!/usr/bin/env python3
"""Print a quick dataset inventory for the benchmark workspace."""

from __future__ import annotations

import argparse
from pathlib import Path


def count_files(path: Path, patterns: tuple[str, ...]) -> int:
    if not path.exists():
        return 0
    total = 0
    for pattern in patterns:
        total += sum(1 for _ in path.rglob(pattern))
    return total


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="datasets/raw")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()

    checks = [
        ("BARN", root / "barn", ("*.pgm", "*.yaml", "*.world", "*.csv")),
        ("OpenLORIS", root / "openloris", ("*.bag", "*.csv", "*.txt", "*.yaml", "*.zip")),
        ("MIT Stata", root / "mit_stata", ("*.bag", "*.pgm", "*.info", "*.xml")),
    ]

    print(f"Dataset root: {root}\n")
    for name, path, patterns in checks:
        n = count_files(path, patterns)
        status = "FOUND" if n else "MISSING"
        print(f"{name:12s} {status:8s} {n:6d} matching file(s)  {path}")


if __name__ == "__main__":
    main()
