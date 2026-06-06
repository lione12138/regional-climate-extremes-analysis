"""Create DEM-based study-region maps using public Terrarium elevation tiles."""

from __future__ import annotations

import math
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import requests  # noqa: E402
import xarray as xr  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

from src.config import INTERIM_DATA_DIR, MAP_DIR, PROCESSED_DATA_DIR  # noqa: E402


MODEL = "mri_esm2_0"
TILE_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
TILE_CACHE = INTERIM_DATA_DIR / "dem_tiles"
UGENT_BLUE = "#1e64c8"
UGENT_YELLOW = "#ffd200"
INK = "#202020"


def lonlat_to_tile(lon: float, lat: float, zoom: int) -> tuple[int, int]:
    lat_rad = math.radians(lat)
    n = 2**zoom
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return x, y


def tile_to_lonlat(x: int, y: int, zoom: int) -> tuple[float, float]:
    n = 2**zoom
    lon = x / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * y / n)))
    lat = math.degrees(lat_rad)
    return lon, lat


def download_tile(z: int, x: int, y: int) -> Path:
    target = TILE_CACHE / str(z) / str(x) / f"{y}.png"
    if target.exists():
        return target

    target.parent.mkdir(parents=True, exist_ok=True)
    url = TILE_URL.format(z=z, x=x, y=y)
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    target.write_bytes(response.content)
    return target


def terrarium_to_elevation(path: Path) -> np.ndarray:
    image = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    return image[:, :, 0] * 256.0 + image[:, :, 1] + image[:, :, 2] / 256.0 - 32768.0


def fetch_dem(bbox: tuple[float, float, float, float], zoom: int) -> tuple[np.ndarray, tuple[float, float, float, float]]:
    west, south, east, north = bbox
    x_min, y_max = lonlat_to_tile(west, south, zoom)
    x_max, y_min = lonlat_to_tile(east, north, zoom)

    rows = []
    for y in range(y_min, y_max + 1):
        row = []
        for x in range(x_min, x_max + 1):
            row.append(terrarium_to_elevation(download_tile(zoom, x, y)))
        rows.append(np.concatenate(row, axis=1))

    dem = np.concatenate(rows, axis=0)
    west_edge, north_edge = tile_to_lonlat(x_min, y_min, zoom)
    east_edge, south_edge = tile_to_lonlat(x_max + 1, y_max + 1, zoom)
    return dem, (west_edge, east_edge, south_edge, north_edge)


def hillshade(elevation: np.ndarray, azimuth: float = 315, altitude: float = 45) -> np.ndarray:
    dy, dx = np.gradient(elevation)
    slope = np.pi / 2.0 - np.arctan(np.hypot(dx, dy))
    aspect = np.arctan2(-dx, dy)
    az = np.radians(azimuth)
    alt = np.radians(altitude)
    shaded = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    return np.clip((shaded + 1) / 2, 0, 1)


def crop_to_bbox(dem: np.ndarray, extent: tuple[float, float, float, float], bbox: tuple[float, float, float, float]):
    west, east, south, north = extent
    bw, bs, be, bn = bbox
    height, width = dem.shape
    x0 = max(0, int((bw - west) / (east - west) * width))
    x1 = min(width, int((be - west) / (east - west) * width))
    y0 = max(0, int((north - bn) / (north - south) * height))
    y1 = min(height, int((north - bs) / (north - south) * height))
    return dem[y0:y1, x0:x1], (bw, be, bs, bn)


def draw_base_dem(ax, dem: np.ndarray, extent: tuple[float, float, float, float], title: str) -> None:
    shade = hillshade(dem)
    ax.imshow(dem, extent=extent, origin="upper", cmap="terrain", alpha=0.55)
    ax.imshow(shade, extent=extent, origin="upper", cmap="gray", alpha=0.12)
    ax.set_title(title, fontsize=13, pad=9)
    ax.set_xlabel("Longitude (degrees east)")
    ax.set_ylabel("Latitude (degrees north)")
    ax.grid(True, color="white", alpha=0.35, linewidth=0.8)
    ax.tick_params(labelsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def add_region(ax) -> None:
    rect = plt.Rectangle((10, 43), 3, 3, fill=False, edgecolor=UGENT_BLUE, linewidth=2.2)
    ax.add_patch(rect)
    ax.scatter([11.8768], [45.4064], marker="*", s=165, color=UGENT_YELLOW, edgecolor=INK, linewidth=1.0, zorder=5)
    ax.text(11.95, 45.53, "Padova", fontsize=10.5, weight="bold", color=INK)


def add_north_arrow(ax, x: float = 0.08, y: float = 0.87) -> None:
    """Add a compact north arrow in axes coordinates."""
    ax.annotate(
        "N",
        xy=(x, y),
        xytext=(x, y - 0.10),
        xycoords="axes fraction",
        textcoords="axes fraction",
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
        arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.0},
    )


def add_scale_bar(ax, length_km: float = 100, location: tuple[float, float] = (0.10, 0.08)) -> None:
    """Add an approximate longitude-based scale bar."""
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    lat = ylim[0] + location[1] * (ylim[1] - ylim[0])
    km_per_degree_lon = 111.32 * math.cos(math.radians(lat))
    length_deg = length_km / km_per_degree_lon
    x0 = xlim[0] + location[0] * (xlim[1] - xlim[0])
    y0 = ylim[0] + location[1] * (ylim[1] - ylim[0])
    ax.plot([x0, x0 + length_deg], [y0, y0], color=INK, lw=2.0, solid_capstyle="butt", zorder=8)
    ax.plot([x0, x0], [y0 - 0.018, y0 + 0.018], color=INK, lw=1.0, zorder=8)
    ax.plot([x0 + length_deg, x0 + length_deg], [y0 - 0.018, y0 + 0.018], color=INK, lw=1.0, zorder=8)
    ax.text(x0 + length_deg / 2, y0 + 0.045, f"{int(length_km)} km", ha="center", va="bottom", fontsize=8.2, color=INK)


def add_map_legend(ax) -> None:
    handles = [
        Patch(facecolor="none", edgecolor=UGENT_BLUE, linewidth=1.5, label="Analysis domain"),
        Patch(facecolor="#9ecae1", edgecolor=UGENT_BLUE, alpha=0.35, label="Selected CMIP6 grid cells"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=UGENT_BLUE, markeredgecolor="white", markersize=5.5, label="Cell centers"),
        Line2D([0], [0], marker="*", color="none", markerfacecolor=UGENT_YELLOW, markeredgecolor=INK, markersize=9, label="Padova"),
    ]
    ax.legend(handles=handles, loc="lower left", frameon=True, framealpha=0.90, fontsize=7.4, borderpad=0.45, labelspacing=0.35, handlelength=1.5)


def grid_cell_edges(values: np.ndarray) -> np.ndarray:
    """Infer grid-cell edges from 1D center coordinates."""
    spacing = np.diff(values)
    first = values[0] - spacing[0] / 2
    last = values[-1] + spacing[-1] / 2
    middle = values[:-1] + spacing / 2
    return np.concatenate([[first], middle, [last]])


def add_selected_grid_cells(ax, lon_values: np.ndarray, lat_values: np.ndarray) -> None:
    lon_edges = grid_cell_edges(lon_values)
    lat_edges = grid_cell_edges(lat_values)
    for i in range(len(lon_values)):
        for j in range(len(lat_values)):
            rect = Rectangle(
                (lon_edges[i], lat_edges[j]),
                lon_edges[i + 1] - lon_edges[i],
                lat_edges[j + 1] - lat_edges[j],
                facecolor="#9ecae1",
                edgecolor=UGENT_BLUE,
                linewidth=0.75,
                alpha=0.25,
                zorder=4,
            )
            ax.add_patch(rect)


def create_italy_dem_overview() -> Path:
    dem, extent = fetch_dem((5.0, 36.0, 19.0, 47.5), zoom=6)
    dem, extent = crop_to_bbox(dem, extent, (5.0, 36.0, 19.0, 47.5))

    fig, ax = plt.subplots(figsize=(7.4, 6.1))
    draw_base_dem(ax, dem, extent, "DEM overview: Italy and study region")
    add_region(ax)
    ax.annotate(
        "Study region\nnear Padova",
        xy=(11.7, 45.4),
        xytext=(14.2, 46.4),
        arrowprops={"arrowstyle": "->", "color": UGENT_BLUE, "lw": 1.3},
        fontsize=10.5,
        bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": UGENT_BLUE, "lw": 0.9},
    )
    ax.set_xlim(5, 19)
    ax.set_ylim(36, 47.5)
    path = MAP_DIR / "italy_dem_study_region.png"
    plt.tight_layout()
    plt.savefig(path, dpi=220, bbox_inches="tight")
    plt.close()
    return path


def create_local_dem_study_region() -> Path:
    dem, extent = fetch_dem((9.4, 42.5, 13.7, 46.6), zoom=8)
    dem, extent = crop_to_bbox(dem, extent, (9.4, 42.5, 13.7, 46.6))

    ds = xr.open_dataset(PROCESSED_DATA_DIR / f"{MODEL}_tas_historical_1990-2014_grid.nc")
    lon, lat = np.meshgrid(ds.lon.values, ds.lat.values)

    fig, ax = plt.subplots(figsize=(7.4, 6.1))
    draw_base_dem(ax, dem, extent, "DEM-based study region and CMIP6 grid")
    add_region(ax)
    ax.scatter(lon, lat, s=58, color=UGENT_BLUE, edgecolor="white", linewidth=0.9, zorder=4, label="MRI-ESM2-0 grid centers")
    ax.annotate(
        "3 x 3 model grid",
        xy=(12.375, 45.42),
        xytext=(12.65, 46.08),
        arrowprops={"arrowstyle": "->", "color": UGENT_BLUE, "lw": 1.2},
        fontsize=10,
        bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": UGENT_BLUE, "lw": 0.8},
    )
    ax.text(10.08, 43.08, "43-46 N\n10-13 E", fontsize=10.5, color=UGENT_BLUE, weight="bold")
    ax.set_xlim(9.4, 13.7)
    ax.set_ylim(42.5, 46.6)
    ax.legend(loc="lower right", frameon=True, framealpha=0.86, fontsize=9)
    path = MAP_DIR / "local_dem_study_region_grid.png"
    plt.tight_layout()
    plt.savefig(path, dpi=220, bbox_inches="tight")
    plt.close()
    return path


def create_publication_study_region_map() -> Path:
    """Create a study region map with Italy inset."""
    local_dem, local_extent = fetch_dem((9.35, 42.45, 13.75, 46.65), zoom=8)
    local_dem, local_extent = crop_to_bbox(local_dem, local_extent, (9.35, 42.45, 13.75, 46.65))
    italy_dem, italy_extent = fetch_dem((5.5, 35.5, 19.5, 47.8), zoom=6)
    italy_dem, italy_extent = crop_to_bbox(italy_dem, italy_extent, (5.5, 35.5, 19.5, 47.8))

    ds = xr.open_dataset(PROCESSED_DATA_DIR / f"{MODEL}_tas_historical_1990-2014_grid.nc")
    lon, lat = np.meshgrid(ds.lon.values, ds.lat.values)

    fig, ax = plt.subplots(figsize=(7.2, 8.8))
    draw_base_dem(ax, local_dem, local_extent, "Analysis domain and selected CMIP6 grid cells")
    rect = plt.Rectangle((10, 43), 3, 3, fill=False, edgecolor=UGENT_BLUE, linewidth=1.45, zorder=6)
    ax.add_patch(rect)
    add_selected_grid_cells(ax, ds.lon.values, ds.lat.values)
    ax.scatter(lon, lat, s=30, color=UGENT_BLUE, edgecolor="white", linewidth=0.75, zorder=7)
    ax.scatter([11.8768], [45.4064], marker="*", s=95, color=UGENT_YELLOW, edgecolor=INK, linewidth=0.8, zorder=8)
    ax.text(12.00, 45.50, "Padova", fontsize=8.4, weight="bold", color=INK, zorder=8)
    ax.set_xlim(9.35, 13.75)
    ax.set_ylim(42.45, 46.65)
    ax.tick_params(top=True, labeltop=True, right=True, labelright=False)
    add_north_arrow(ax, x=0.91, y=0.89)
    add_scale_bar(ax, location=(0.32, 0.075))
    add_map_legend(ax)

    inset = fig.add_axes([0.66, 0.235, 0.25, 0.19])
    draw_base_dem(inset, italy_dem, italy_extent, "")
    inset.set_title("", fontsize=8.5, pad=2)
    inset.set_xlabel("")
    inset.set_ylabel("")
    inset.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    inset.set_xlim(5.5, 19.5)
    inset.set_ylim(35.5, 47.8)
    inset_rect = plt.Rectangle((10, 43), 3, 3, fill=False, edgecolor=UGENT_BLUE, linewidth=1.2, zorder=5)
    inset.add_patch(inset_rect)
    inset.scatter([11.8768], [45.4064], marker="*", s=35, color=UGENT_YELLOW, edgecolor=INK, linewidth=0.5, zorder=6)
    inset.annotate(
        "",
        xy=(11.9, 45.4),
        xytext=(16.2, 46.4),
        arrowprops={"arrowstyle": "->", "color": UGENT_BLUE, "lw": 0.8},
    )
    for spine in inset.spines.values():
        spine.set_linewidth(1.0)
        spine.set_edgecolor(INK)

    path = MAP_DIR / "study_region_map.png"
    fig.subplots_adjust(left=0.11, right=0.96, bottom=0.12, top=0.91)
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    return path


def main() -> None:
    outputs = [create_italy_dem_overview(), create_local_dem_study_region(), create_publication_study_region_map()]
    print("Created DEM maps:")
    for path in outputs:
        print(f"  {path}")


if __name__ == "__main__":
    main()
