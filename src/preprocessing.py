"""Preprocessing helpers for CMIP6 precipitation and temperature data."""

from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import xarray as xr

from .config import INTERIM_DATA_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR


MODEL_ID = "mri_esm2_0"
MODEL_LABEL = "MRI-ESM2-0"

VARIABLE_NAME_MAP = {
    "near_surface_air_temperature": "tas",
    "precipitation": "pr",
}

OUTPUT_UNIT_MAP = {
    "tas": "degC",
    "pr": "mm day-1",
}


def unzip_raw_files(model_id: str = MODEL_ID, overwrite: bool = False) -> list[Path]:
    """Extract NetCDF files from raw CDS zip archives into ``data/interim``."""
    output_dir = INTERIM_DATA_DIR / model_id
    output_dir.mkdir(parents=True, exist_ok=True)

    extracted: list[Path] = []
    for zip_path in sorted(RAW_DATA_DIR.glob(f"{model_id}*.zip")):
        if "smoke-test" in zip_path.name:
            continue

        with zipfile.ZipFile(zip_path) as archive:
            for member in archive.namelist():
                if not member.endswith(".nc"):
                    continue

                target = output_dir / Path(member).name
                if target.exists() and not overwrite:
                    extracted.append(target)
                    continue

                with archive.open(member) as source, target.open("wb") as destination:
                    destination.write(source.read())
                extracted.append(target)

    return extracted


def convert_units(data_array: xr.DataArray, variable_id: str) -> xr.DataArray:
    """Convert CMIP6 native units to analysis-friendly units."""
    converted = data_array.copy()

    if variable_id == "tas":
        converted = converted - 273.15
        converted.attrs["units"] = OUTPUT_UNIT_MAP[variable_id]
        converted.attrs["long_name"] = "Near-surface air temperature"
    elif variable_id == "pr":
        converted = converted * 86400.0
        converted.attrs["units"] = OUTPUT_UNIT_MAP[variable_id]
        converted.attrs["long_name"] = "Daily precipitation"
    else:
        raise ValueError(f"Unsupported variable id: {variable_id}")

    return converted


def combine_variable_files(files: list[Path], variable_id: str) -> xr.Dataset:
    """Open, concatenate, and unit-convert files for a single variable."""
    selected = [path for path in files if path.name.startswith(f"{variable_id}_day_")]
    if not selected:
        raise FileNotFoundError(f"No files found for variable {variable_id}")

    ds = xr.open_mfdataset(
        selected,
        combine="by_coords",
        data_vars="minimal",
        coords="minimal",
        compat="override",
        parallel=False,
    ).sortby("time")

    converted = convert_units(ds[variable_id], variable_id)
    out = converted.to_dataset(name=variable_id)
    out.attrs.update(
        {
            "source_model": MODEL_LABEL,
            "variant_label": ds.attrs.get("variant_label", ""),
            "grid_label": ds.attrs.get("grid_label", ""),
            "source_files": "; ".join(path.name for path in selected),
            "preprocessing": "Converted tas from K to degC and pr from kg m-2 s-1 to mm day-1 where applicable.",
        }
    )
    return out


def split_period(ds: xr.Dataset, start: str, end: str) -> xr.Dataset:
    """Select a closed time interval."""
    return ds.sel(time=slice(start, end))


def save_dataset(ds: xr.Dataset, path: Path) -> Path:
    """Save a dataset with lightweight compression."""
    path.parent.mkdir(parents=True, exist_ok=True)
    encoding = {
        name: {"zlib": True, "complevel": 4}
        for name in ds.data_vars
        if name not in {"time_bnds", "lat_bnds", "lon_bnds"}
    }
    ds.to_netcdf(path, encoding=encoding)
    return path


def save_regional_mean(ds: xr.Dataset, variable_id: str, path: Path) -> Path:
    """Save an area-mean daily time series.

    The grid is small, but cosine-latitude weighting still avoids giving
    northern grid cells slightly too much influence.
    """
    weights = np.cos(np.deg2rad(ds["lat"]))
    regional = ds[variable_id].weighted(weights).mean(("lat", "lon"))
    regional.attrs.update(ds[variable_id].attrs)
    out = regional.to_dataset(name=variable_id)
    out.attrs.update(ds.attrs)
    out.attrs["aggregation"] = "Cosine-latitude-weighted regional mean over lat 43-46 N, lon 10-13 E."
    return save_dataset(out, path)


def preprocess_project_data(overwrite: bool = False) -> list[Path]:
    """Run the full preprocessing workflow."""
    files = unzip_raw_files(overwrite=overwrite)
    outputs: list[Path] = []

    tas = combine_variable_files(files, "tas")
    pr = combine_variable_files(files, "pr")

    datasets = {
        "tas_historical_1990-2014": split_period(tas, "1990-01-01", "2014-12-31"),
        "tas_ssp370_2091-2100": split_period(tas, "2091-01-01", "2100-12-31"),
        "pr_historical_1990-2014": split_period(pr, "1990-01-01", "2014-12-31"),
        "pr_ssp370_2071-2100": split_period(pr, "2071-01-01", "2100-12-31"),
        "pr_ssp370_2091-2100": split_period(pr, "2091-01-01", "2100-12-31"),
    }

    for label, dataset in datasets.items():
        variable_id = "tas" if label.startswith("tas") else "pr"
        grid_path = PROCESSED_DATA_DIR / f"{MODEL_ID}_{label}_grid.nc"
        mean_path = PROCESSED_DATA_DIR / f"{MODEL_ID}_{label}_regional_mean.nc"
        outputs.append(save_dataset(dataset, grid_path))
        outputs.append(save_regional_mean(dataset, variable_id, mean_path))

    return outputs
