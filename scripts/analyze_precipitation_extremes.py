"""Analyze projected precipitation extremes for 2071-2100."""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd  # noqa: E402
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from src.config import FIGURE_DIR, PROCESSED_DATA_DIR, TABLE_DIR  # noqa: E402
from src.extremes import (  # noqa: E402
    annual_maxima,
    bootstrap_return_levels,
    compare_annual_maxima,
    fit_gev,
    return_levels,
)
from src.plotting import (  # noqa: E402
    plot_annual_maxima_boxplot,
    plot_gev_fit_diagnostic,
    plot_return_level_comparison,
    plot_return_levels,
)
from src.statistics import load_series  # noqa: E402


MODEL = "mri_esm2_0"


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    pr_hist = load_series(PROCESSED_DATA_DIR / f"{MODEL}_pr_historical_1990-2014_regional_mean.nc", "pr")
    pr_future_ext = load_series(PROCESSED_DATA_DIR / f"{MODEL}_pr_ssp370_2071-2100_regional_mean.nc", "pr")

    hist_maxima = annual_maxima(pr_hist)
    future_maxima = annual_maxima(pr_future_ext)

    pd.DataFrame(
        {
            "year": hist_maxima.index,
            "annual_max_daily_precipitation_mm_day": hist_maxima.values,
            "period": "1990-2014",
        }
    ).to_csv(TABLE_DIR / "historical_annual_max_precipitation.csv", index=False)

    pd.DataFrame(
        {
            "year": future_maxima.index,
            "annual_max_daily_precipitation_mm_day": future_maxima.values,
            "period": "2071-2100",
        }
    ).to_csv(TABLE_DIR / "future_annual_max_precipitation.csv", index=False)

    hist_params = fit_gev(hist_maxima)
    future_params = fit_gev(future_maxima)
    pd.DataFrame(
        [
            {"period": "Historical", **hist_params},
            {"period": "Future", **future_params},
        ]
    ).to_csv(TABLE_DIR / "gev_parameters_pr_historical_vs_future.csv", index=False)
    pd.DataFrame([future_params]).to_csv(TABLE_DIR / "gev_parameters_pr_2071-2100.csv", index=False)
    x_values = np.linspace(
        future_maxima.min() * 0.9,
        future_maxima.max() * 1.12,
        300,
    )
    pdf_values = stats.genextreme.pdf(
        x_values,
        future_params["shape_scipy"],
        loc=future_params["location"],
        scale=future_params["scale"],
    )
    plot_gev_fit_diagnostic(
        future_maxima,
        x_values,
        pdf_values,
        future_params,
        FIGURE_DIR / "gev_fit_diagnostic_pr_2071-2100.png",
    )

    periods = [2, 5, 10, 20, 30, 50, 100]
    levels = return_levels(future_params, periods)
    ci = bootstrap_return_levels(future_maxima, periods)
    levels = levels.merge(ci, on="return_period_years", how="left")
    levels.to_csv(TABLE_DIR / "gev_return_levels_pr_2071-2100.csv", index=False)
    plot_return_levels(levels, FIGURE_DIR / "gev_return_levels_pr_2071-2100.png")

    comparison_levels = pd.concat(
        [
            return_levels(hist_params, [10, 20]).assign(period="Historical"),
            return_levels(future_params, [10, 20]).assign(period="Future"),
        ],
        ignore_index=True,
    )
    comparison_levels.to_csv(TABLE_DIR / "gev_return_levels_historical_vs_future_10-20yr.csv", index=False)
    plot_annual_maxima_boxplot(
        hist_maxima,
        future_maxima,
        FIGURE_DIR / "annual_max_precipitation_boxplot.png",
    )
    plot_return_level_comparison(
        comparison_levels,
        FIGURE_DIR / "gev_return_level_comparison_10-20yr.png",
    )

    maxima_comparison = compare_annual_maxima(hist_maxima, future_maxima)
    pd.DataFrame([maxima_comparison]).to_csv(
        TABLE_DIR / "annual_max_precipitation_significance.csv",
        index=False,
    )

    print("Precipitation-extremes analysis completed.")


if __name__ == "__main__":
    main()
