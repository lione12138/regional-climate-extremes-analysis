"""Preprocess downloaded CMIP6 zip files into analysis-ready NetCDF files."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.preprocessing import preprocess_project_data  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Re-extract raw zip files and overwrite processed NetCDF outputs.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    outputs = preprocess_project_data(overwrite=args.overwrite)
    print("Created processed files:")
    for path in outputs:
        print(f"  {path}")


if __name__ == "__main__":
    main()
