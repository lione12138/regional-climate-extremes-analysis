"""Project configuration for the CMIP6 climate analysis."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
INTERIM_DATA_DIR = DATA_DIR / "interim"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

OUTPUT_DIR = PROJECT_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"
TABLE_DIR = OUTPUT_DIR / "tables"
MAP_DIR = OUTPUT_DIR / "maps"

REGION = {
    "lat_min": 43.0,
    "lat_max": 46.0,
    "lon_min": 10.0,
    "lon_max": 13.0,
}

SCENARIO = "ssp370"

PERIODS = {
    "historical": ("1990-01-01", "2014-12-31"),
    "future_late": ("2091-01-01", "2100-12-31"),
    "future_extremes": ("2071-01-01", "2100-12-31"),
}

VARIABLES = {
    "precipitation": "pr",
    "temperature": "tas",
}
