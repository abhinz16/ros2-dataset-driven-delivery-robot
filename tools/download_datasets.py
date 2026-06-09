#!/usr/bin/env python3
"""Download public datasets used by the delivery robot benchmark.

The ROS 2 package itself is intentionally small. Large datasets are downloaded
with this script so that colcon builds stay fast and reproducible.

Notes:
- BARN has a direct public zip file.
- OpenLORIS is hosted on Hugging Face and can be downloaded with huggingface_hub.
- MIT Stata logs are hosted in a public Google Drive folder; gdown is used for
  the full bag download, while the occupancy maps can be downloaded directly.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import urljoin

import requests
from tqdm import tqdm

BARN_URL = "https://www.cs.utexas.edu/~xiao/BARN/BARN_dataset.zip"
MIT_STATA_DRIVE_FOLDER = "https://drive.google.com/drive/folders/1-YzErBx3KbbkfDpBE4cNegJcuVGwhFts"
MIT_STATA_OCCUPANCY_INDEX = "https://projects.csail.mit.edu/stata/models/occupancy_maps/"
MIT_STATA_OCCUPANCY_FILES = [
    "FP_01.pgm", "FP_01_02_combined.pgm", "FP_01_centered.pgm", "FP_02.pgm",
    "FP_03.pgm", "FP_04.pgm", "FP_05.pgm", "FP_06.pgm", "FP_07.pgm", "FP_08.pgm",
]
OPENLORIS_REPO_ID = "shixuesong/openloris-scene"

BIG_DOWNLOAD_WARNING = """
This command can download a very large amount of data.
OpenLORIS and MIT Stata can require tens of GB to multiple TB depending on what
is selected. Make sure you have enough disk space and a stable connection.
""".strip()


def mkdir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def confirm_or_exit(yes: bool) -> None:
    if yes:
        return
    print(BIG_DOWNLOAD_WARNING)
    ans = input("Continue? [y/N]: ").strip().lower()
    if ans not in {"y", "yes"}:
        print("Cancelled.")
        sys.exit(0)


def stream_download(url: str, dst: Path, chunk_size: int = 1024 * 1024) -> Path:
    mkdir(dst.parent)
    if dst.exists() and dst.stat().st_size > 0:
        print(f"Already exists: {dst}")
        return dst
    with requests.get(url, stream=True, timeout=60 * 30) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        with open(dst, "wb") as f, tqdm(
            total=total,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
            desc=dst.name,
        ) as bar:
            for chunk in r.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    bar.update(len(chunk))
    return dst


def unzip_file(zip_path: Path, out_dir: Path) -> None:
    marker = out_dir / ".extracted"
    if marker.exists():
        print(f"Already extracted: {out_dir}")
        return
    mkdir(out_dir)
    with zipfile.ZipFile(zip_path, "r") as zf:
        members = zf.infolist()
        for item in tqdm(members, desc=f"Extracting {zip_path.name}", unit="file"):
            zf.extract(item, out_dir)
    marker.write_text(time.strftime("%Y-%m-%d %H:%M:%S"))


def download_barn(root: Path) -> None:
    out_dir = root / "barn"
    mkdir(out_dir)
    zip_path = out_dir / "BARN_dataset.zip"
    stream_download(BARN_URL, zip_path)
    unzip_file(zip_path, out_dir / "extracted")


def download_mit_stata_maps(root: Path) -> None:
    out_dir = root / "mit_stata" / "occupancy_maps"
    mkdir(out_dir)
    for name in MIT_STATA_OCCUPANCY_FILES:
        stream_download(urljoin(MIT_STATA_OCCUPANCY_INDEX, name), out_dir / name)


def download_mit_stata_full(root: Path) -> None:
    try:
        import gdown
    except ImportError as exc:
        raise RuntimeError("Install gdown first: python3 -m pip install gdown") from exc
    out_dir = root / "mit_stata" / "bags"
    mkdir(out_dir)
    print("Downloading MIT Stata Google Drive folder. This may be very large.")
    gdown.download_folder(MIT_STATA_DRIVE_FOLDER, output=str(out_dir), quiet=False, use_cookies=False)


def download_openloris(root: Path, full: bool) -> None:
    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise RuntimeError("Install huggingface_hub first: python3 -m pip install huggingface_hub") from exc

    out_dir = root / "openloris"
    mkdir(out_dir)
    if full:
        allow_patterns = None
    else:
        # Lightweight useful default: metadata, yaml/csv/txt, and small ground-truth archive.
        # Use --full to pull all bags/packages.
        allow_patterns = ["*.md", "*.txt", "*.yaml", "*.yml", "*.csv", "package/groundtruth.zip"]
    print("Downloading OpenLORIS from Hugging Face...")
    snapshot_download(
        repo_id=OPENLORIS_REPO_ID,
        repo_type="dataset",
        local_dir=str(out_dir),
        local_dir_use_symlinks=False,
        allow_patterns=allow_patterns,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Download public datasets for the ROS 2 delivery robot benchmark.")
    parser.add_argument("--root", default="datasets/raw", help="Download root directory.")
    parser.add_argument("--all", action="store_true", help="Download all supported datasets.")
    parser.add_argument("--barn", action="store_true", help="Download the BARN dataset zip and extract it.")
    parser.add_argument("--openloris", action="store_true", help="Download OpenLORIS metadata/small files by default.")
    parser.add_argument("--openloris-full", action="store_true", help="Download the full OpenLORIS Hugging Face dataset.")
    parser.add_argument("--mit-stata-maps", action="store_true", help="Download MIT Stata occupancy maps only.")
    parser.add_argument("--mit-stata-full", action="store_true", help="Download full MIT Stata Google Drive bag folder.")
    parser.add_argument("--yes", "-y", action="store_true", help="Skip large-download confirmation.")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    mkdir(root)

    wants_large = args.all or args.openloris_full or args.mit_stata_full
    if wants_large:
        confirm_or_exit(args.yes)

    if args.all or args.barn:
        download_barn(root)
    if args.all or args.openloris or args.openloris_full:
        download_openloris(root, full=(args.all or args.openloris_full))
    if args.all or args.mit_stata_maps:
        download_mit_stata_maps(root)
    if args.all or args.mit_stata_full:
        download_mit_stata_full(root)

    print("\nDataset download step finished.")
    print(f"Data root: {root}")


if __name__ == "__main__":
    main()
