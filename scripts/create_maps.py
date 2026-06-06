"""Create map-style figures for the study region and spatial changes."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import xarray as xr  # noqa: E402

from src.config import MAP_DIR, PROCESSED_DATA_DIR  # noqa: E402


MODEL = "mri_esm2_0"
UGENT_BLUE = "#1e64c8"
UGENT_YELLOW = "#ffd200"
WARM = "#b24745"
COOL = "#2f6f8f"


def style_axes(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, alpha=0.25)
    ax.set_xlabel("Longitude (degrees east)")
    ax.set_ylabel("Latitude (degrees north)")


def save(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=220, bbox_inches="tight")
    plt.close()


def create_study_region_map() -> Path:
    ds = xr.open_dataset(PROCESSED_DATA_DIR / f"{MODEL}_tas_historical_1990-2014_grid.nc")
    lon, lat = np.meshgrid(ds.lon.values, ds.lat.values)

    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    ax.set_title("Study region and MRI-ESM2-0 grid cells", fontsize=16, pad=12)
    ax.set_xlim(9.4, 13.6)
    ax.set_ylim(42.5, 46.5)
    style_axes(ax)

    region = plt.Rectangle(
        (10, 43),
        3,
        3,
        facecolor="#e9f0fa",
        edgecolor=UGENT_BLUE,
        linewidth=2.4,
        label="Requested region",
    )
    ax.add_patch(region)
    ax.scatter(lon, lat, s=90, color=UGENT_BLUE, edgecolor="white", linewidth=1.2, zorder=3, label="Model grid cell centers")
    ax.scatter([11.8768], [45.4064], marker="*", s=180, color=UGENT_YELLOW, edgecolor="#202020", linewidth=1.0, zorder=4, label="Padova")

    ax.annotate(
        "3 x 3 native-grid cells",
        xy=(12.375, 45.42028),
        xytext=(12.55, 46.12),
        arrowprops={"arrowstyle": "->", "color": UGENT_BLUE, "lw": 1.6},
        fontsize=11,
        color="#202020",
    )
    ax.annotate(
        "43-46 N\n10-13 E",
        xy=(10.05, 43.05),
        xytext=(9.55, 42.78),
        fontsize=11,
        color=UGENT_BLUE,
        fontweight="bold",
    )
    ax.legend(loc="lower right", frameon=False)

    path = MAP_DIR / "study_region_grid.png"
    save(path)
    return path


def spatial_mean(path: Path, variable: str) -> xr.DataArray:
    ds = xr.open_dataset(path)
    if variable == "tas":
        return ds[variable].mean("time")
    return ds[variable].resample(time="YE").sum().mean("time")


def create_spatial_change_map(variable: str, title: str, units: str, output_name: str) -> Path:
    if variable == "tas":
        hist = spatial_mean(PROCESSED_DATA_DIR / f"{MODEL}_tas_historical_1990-2014_grid.nc", "tas")
        fut = spatial_mean(PROCESSED_DATA_DIR / f"{MODEL}_tas_ssp370_2091-2100_grid.nc", "tas")
        cmap = "Reds"
    else:
        hist = spatial_mean(PROCESSED_DATA_DIR / f"{MODEL}_pr_historical_1990-2014_grid.nc", "pr")
        fut = spatial_mean(PROCESSED_DATA_DIR / f"{MODEL}_pr_ssp370_2091-2100_grid.nc", "pr")
        cmap = "BrBG"

    change = fut - hist
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    ax.set_title(title, fontsize=16, pad=12)
    style_axes(ax)
    mesh = ax.pcolormesh(change.lon, change.lat, change, shading="nearest", cmap=cmap)
    ax.scatter(change.lon, change.lat, s=18, color="#202020", alpha=0.7)
    cbar = plt.colorbar(mesh, ax=ax)
    cbar.set_label(units)
    ax.set_xlim(9.7, 13.3)
    ax.set_ylim(42.8, 46.2)
    ax.annotate(
        "Regional mean\nreported in slides",
        xy=(11.25, 44.30),
        xytext=(12.25, 45.75),
        arrowprops={"arrowstyle": "->", "color": UGENT_BLUE, "lw": 1.6},
        fontsize=11,
        color="#202020",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": UGENT_BLUE, "lw": 1},
    )
    path = MAP_DIR / output_name
    save(path)
    return path


def main() -> None:
    outputs = [
        create_study_region_map(),
        create_spatial_change_map("tas", "Mean temperature change, 2091-2100 minus 1990-2014", "degC", "temperature_change_map.png"),
        create_spatial_change_map("pr", "Annual precipitation change, 2091-2100 minus 1990-2014", "mm/year", "precipitation_change_map.png"),
    ]
    print("Created map figures:")
    for path in outputs:
        print(f"  {path}")


if __name__ == "__main__":
    main()
