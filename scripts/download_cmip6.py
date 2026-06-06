"""Download the CMIP6 data required for the project."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.download import (  # noqa: E402
    CdsRequestSpec,
    build_project_specs,
    download_cmip6_spec,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model",
        default="mri_esm2_0",
        help="CDS CMIP6 model id. Default: mri_esm2_0.",
    )
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Download only one small January 1990 historical temperature subset.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing downloaded zip files.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.smoke_test:
        specs = [
            CdsRequestSpec(
                experiment="historical",
                variable="near_surface_air_temperature",
                years=(1990,),
                period_label="1990-smoke-test",
                model=args.model,
            )
        ]
    else:
        specs = build_project_specs(model=args.model)

    for spec in specs:
        download_cmip6_spec(spec, overwrite=args.overwrite)


if __name__ == "__main__":
    main()
