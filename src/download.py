"""Data download helpers for CMIP6 data from the Copernicus CDS.

The CDS API requires a local ``~/.cdsapirc`` file containing a personal access
token. See ``docs/cds_api_setup.md`` before running this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import RAW_DATA_DIR, REGION, SCENARIO


CDS_DATASET = "projections-cmip6"
DEFAULT_MODEL = "mri_esm2_0"


@dataclass(frozen=True)
class CdsRequestSpec:
    """One CMIP6 request to submit to the CDS."""

    experiment: str
    variable: str
    years: tuple[int, ...]
    period_label: str
    model: str = DEFAULT_MODEL


def require_cds_credentials() -> Path:
    """Return the expected CDS credentials path or raise a helpful error."""
    credentials = Path.home() / ".cdsapirc"
    if not credentials.exists():
        raise FileNotFoundError(
            f"CDS credentials were not found at {credentials}. "
            "Create this file following docs/cds_api_setup.md."
        )
    return credentials


def build_target_path(model: str, experiment: str, variable: str, period_label: str) -> Path:
    """Build a consistent output filename for a raw CDS download."""
    filename = (
        f"{model}_{experiment}_{variable}_"
        f"lat{REGION['lat_min']:.0f}-{REGION['lat_max']:.0f}_"
        f"lon{REGION['lon_min']:.0f}-{REGION['lon_max']:.0f}_"
        f"{period_label}.zip"
    )
    return RAW_DATA_DIR / filename


def build_cmip6_request(spec: CdsRequestSpec) -> dict:
    """Create a CDS API request dictionary for one CMIP6 subset."""
    return {
        "temporal_resolution": "daily",
        "experiment": spec.experiment,
        "variable": spec.variable,
        "model": spec.model,
        "year": [str(year) for year in spec.years],
        "month": [f"{month:02d}" for month in range(1, 13)],
        "area": [
            REGION["lat_max"],
            REGION["lon_min"],
            REGION["lat_min"],
            REGION["lon_max"],
        ],
        "format": "zip",
    }


def download_request(dataset: str, request: dict, target: Path) -> None:
    """Submit a CDS API request and save it to ``target``."""
    require_cds_credentials()

    try:
        import cdsapi
    except ImportError as exc:
        raise ImportError(
            "The cdsapi package is not installed. Run: pip install \"cdsapi>=0.7.7\""
        ) from exc

    target.parent.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client()
    client.retrieve(dataset, request, str(target))


def download_cmip6_spec(spec: CdsRequestSpec, overwrite: bool = False) -> Path:
    """Download one CMIP6 request and return the saved file path."""
    target = build_target_path(
        model=spec.model,
        experiment=spec.experiment,
        variable=spec.variable,
        period_label=spec.period_label,
    )

    if target.exists() and not overwrite:
        print(f"Skipping existing file: {target}")
        return target

    request = build_cmip6_request(spec)
    print(f"Downloading {target.name}")
    download_request(CDS_DATASET, request, target)
    return target


def five_year_chunks(start_year: int, end_year: int) -> list[tuple[int, int]]:
    """Split an inclusive year range into five-year chunks."""
    chunks = []
    current = start_year
    while current <= end_year:
        chunk_end = min(current + 4, end_year)
        chunks.append((current, chunk_end))
        current = chunk_end + 1
    return chunks


def build_project_specs(model: str = DEFAULT_MODEL) -> list[CdsRequestSpec]:
    """Build the complete set of requests needed for the project."""
    specs: list[CdsRequestSpec] = []

    for variable in ("near_surface_air_temperature", "precipitation"):
        for start, end in five_year_chunks(1990, 2014):
            specs.append(
                CdsRequestSpec(
                    experiment="historical",
                    variable=variable,
                    years=tuple(range(start, end + 1)),
                    period_label=f"{start}-{end}",
                    model=model,
                )
            )

    for start, end in five_year_chunks(2071, 2100):
        specs.append(
            CdsRequestSpec(
                experiment=SCENARIO.replace("ssp370", "ssp3_7_0"),
                variable="precipitation",
                years=tuple(range(start, end + 1)),
                period_label=f"{start}-{end}",
                model=model,
            )
        )

    for start, end in five_year_chunks(2091, 2100):
        specs.append(
            CdsRequestSpec(
                experiment=SCENARIO.replace("ssp370", "ssp3_7_0"),
                variable="near_surface_air_temperature",
                years=tuple(range(start, end + 1)),
                period_label=f"{start}-{end}",
                model=model,
            )
        )

    return specs
