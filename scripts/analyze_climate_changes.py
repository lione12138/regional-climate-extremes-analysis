"""Analyze mean, variability, distributions, and significance of climate changes."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd  # noqa: E402

from src.config import FIGURE_DIR, PROCESSED_DATA_DIR, TABLE_DIR  # noqa: E402
from src.plotting import (  # noqa: E402
    plot_annual_comparison,
    plot_distribution,
    plot_monthly_climatology,
    plot_monthly_climatology_with_difference,
)
from src.statistics import (  # noqa: E402
    annual_series,
    annual_summary,
    bootstrap_mean_change,
    compare_periods,
    daily_summary,
    load_series,
    monthly_climatology,
)


MODEL = "mri_esm2_0"


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    tas_hist = load_series(PROCESSED_DATA_DIR / f"{MODEL}_tas_historical_1990-2014_regional_mean.nc", "tas")
    tas_fut = load_series(PROCESSED_DATA_DIR / f"{MODEL}_tas_ssp370_2091-2100_regional_mean.nc", "tas")
    pr_hist = load_series(PROCESSED_DATA_DIR / f"{MODEL}_pr_historical_1990-2014_regional_mean.nc", "pr")
    pr_fut = load_series(PROCESSED_DATA_DIR / f"{MODEL}_pr_ssp370_2091-2100_regional_mean.nc", "pr")

    daily_rows = [
        daily_summary(tas_hist, "tas", "1990-2014"),
        daily_summary(tas_fut, "tas", "2091-2100"),
        daily_summary(pr_hist, "pr", "1990-2014"),
        daily_summary(pr_fut, "pr", "2091-2100"),
    ]
    annual_rows = [
        annual_summary(tas_hist, "tas", "1990-2014"),
        annual_summary(tas_fut, "tas", "2091-2100"),
        annual_summary(pr_hist, "pr", "1990-2014"),
        annual_summary(pr_fut, "pr", "2091-2100"),
    ]
    comparison_rows = [
        compare_periods(tas_hist, tas_fut, "tas"),
        compare_periods(pr_hist, pr_fut, "pr"),
    ]
    bootstrap_rows = [
        bootstrap_mean_change(tas_hist, tas_fut, "tas"),
        bootstrap_mean_change(pr_hist, pr_fut, "pr"),
    ]

    pd.DataFrame(daily_rows).to_csv(TABLE_DIR / "daily_summary_1990-2014_vs_2091-2100.csv", index=False)
    pd.DataFrame(annual_rows).to_csv(TABLE_DIR / "annual_summary_1990-2014_vs_2091-2100.csv", index=False)
    pd.DataFrame(comparison_rows).to_csv(TABLE_DIR / "period_comparison_significance.csv", index=False)
    pd.DataFrame(bootstrap_rows).to_csv(TABLE_DIR / "bootstrap_mean_change_ci.csv", index=False)

    monthly = pd.concat(
        [
            monthly_climatology(tas_hist, "tas", "1990-2014"),
            monthly_climatology(tas_fut, "tas", "2091-2100"),
            monthly_climatology(pr_hist, "pr", "1990-2014"),
            monthly_climatology(pr_fut, "pr", "2091-2100"),
        ],
        ignore_index=True,
    )
    monthly.to_csv(TABLE_DIR / "monthly_climatology.csv", index=False)

    plot_annual_comparison(
        annual_series(tas_hist, "mean"),
        annual_series(tas_fut, "mean"),
        "temperature",
        "Annual mean temperature (degC)",
        FIGURE_DIR / "annual_temperature_comparison.png",
    )
    plot_annual_comparison(
        annual_series(pr_hist, "sum"),
        annual_series(pr_fut, "sum"),
        "precipitation",
        "Annual precipitation total (mm)",
        FIGURE_DIR / "annual_precipitation_comparison.png",
    )
    plot_monthly_climatology(
        monthly[monthly["variable"] == "tas"],
        "temperature",
        "Temperature (degC)",
        FIGURE_DIR / "monthly_temperature_climatology.png",
    )
    plot_monthly_climatology_with_difference(
        monthly[monthly["variable"] == "pr"],
        "precipitation",
        "Daily precipitation (mm/day)",
        FIGURE_DIR / "monthly_precipitation_climatology.png",
    )
    plot_distribution(
        tas_hist,
        tas_fut,
        "temperature",
        "Temperature (degC)",
        FIGURE_DIR / "daily_temperature_distribution.png",
    )
    plot_distribution(
        pr_hist,
        pr_fut,
        "precipitation",
        "Daily precipitation (mm/day)",
        FIGURE_DIR / "daily_precipitation_distribution.png",
    )

    print("Climate-change analysis completed.")


if __name__ == "__main__":
    main()
