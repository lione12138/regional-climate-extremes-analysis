"""Statistical summaries and hypothesis tests for climate variables."""

from __future__ import annotations

import numpy as np
import pandas as pd
import xarray as xr
from scipy import stats


def load_series(path: str, variable: str) -> pd.Series:
    """Load a regional mean NetCDF file as a pandas Series."""
    ds = xr.open_dataset(path)
    series = ds[variable].to_series()
    series.name = variable
    return series


def annual_series(series: pd.Series, agg: str) -> pd.Series:
    """Aggregate a daily series to annual values."""
    if agg == "mean":
        return series.resample("YE").mean()
    if agg == "sum":
        return series.resample("YE").sum()
    if agg == "max":
        return series.resample("YE").max()
    raise ValueError(f"Unsupported aggregation: {agg}")


def daily_summary(series: pd.Series, variable: str, period: str) -> dict:
    """Summarize daily regional mean data."""
    summary = {
        "variable": variable,
        "period": period,
        "n_days": int(series.count()),
        "mean": float(series.mean()),
        "std": float(series.std()),
        "min": float(series.min()),
        "p05": float(series.quantile(0.05)),
        "p50": float(series.quantile(0.50)),
        "p95": float(series.quantile(0.95)),
        "max": float(series.max()),
    }
    if variable == "pr":
        summary["wet_day_frequency_pr_gt_1mm"] = float((series > 1.0).mean())
        summary["coefficient_of_variation"] = float(series.std() / series.mean())
    return summary


def annual_summary(series: pd.Series, variable: str, period: str) -> dict:
    """Summarize annual aggregates."""
    annual = annual_series(series, "mean" if variable == "tas" else "sum")
    return {
        "variable": variable,
        "period": period,
        "annual_metric": "annual_mean_degC" if variable == "tas" else "annual_total_mm",
        "n_years": int(annual.count()),
        "annual_mean": float(annual.mean()),
        "annual_std": float(annual.std()),
        "annual_min": float(annual.min()),
        "annual_max": float(annual.max()),
    }


def compare_periods(
    historical: pd.Series,
    future: pd.Series,
    variable: str,
    historical_label: str = "1990-2014",
    future_label: str = "2091-2100",
) -> dict:
    """Compare historical and future annual aggregates."""
    agg = "mean" if variable == "tas" else "sum"
    hist_annual = annual_series(historical, agg).dropna()
    fut_annual = annual_series(future, agg).dropna()

    mean_change = float(fut_annual.mean() - hist_annual.mean())
    relative_change = float(mean_change / hist_annual.mean() * 100.0)
    variance_ratio = float(fut_annual.var(ddof=1) / hist_annual.var(ddof=1))

    t_test = stats.ttest_ind(fut_annual, hist_annual, equal_var=False)
    mann_whitney = stats.mannwhitneyu(fut_annual, hist_annual, alternative="two-sided")
    levene = stats.levene(fut_annual, hist_annual, center="median")
    ks = stats.ks_2samp(future.dropna(), historical.dropna())

    return {
        "variable": variable,
        "historical_period": historical_label,
        "future_period": future_label,
        "annual_aggregation": agg,
        "historical_annual_mean": float(hist_annual.mean()),
        "future_annual_mean": float(fut_annual.mean()),
        "absolute_change": mean_change,
        "relative_change_percent": relative_change,
        "historical_annual_std": float(hist_annual.std()),
        "future_annual_std": float(fut_annual.std()),
        "variance_ratio_future_over_historical": variance_ratio,
        "welch_t_pvalue": float(t_test.pvalue),
        "mann_whitney_pvalue": float(mann_whitney.pvalue),
        "levene_variance_pvalue": float(levene.pvalue),
        "ks_daily_distribution_pvalue": float(ks.pvalue),
    }


def monthly_climatology(series: pd.Series, variable: str, period: str) -> pd.DataFrame:
    """Compute monthly climatology for a daily series."""
    grouped = series.groupby(series.index.month)
    out = pd.DataFrame(
        {
            "month": range(1, 13),
            "mean": grouped.mean().reindex(range(1, 13)).to_numpy(),
            "std": grouped.std().reindex(range(1, 13)).to_numpy(),
            "p10": grouped.quantile(0.10).reindex(range(1, 13)).to_numpy(),
            "p90": grouped.quantile(0.90).reindex(range(1, 13)).to_numpy(),
        }
    )
    out["variable"] = variable
    out["period"] = period
    return out


def bootstrap_mean_change(
    historical: pd.Series,
    future: pd.Series,
    variable: str,
    n_bootstrap: int = 5000,
    random_seed: int = 42,
) -> dict:
    """Bootstrap annual mean or total changes between periods."""
    rng = np.random.default_rng(random_seed)
    agg = "mean" if variable == "tas" else "sum"
    hist = annual_series(historical, agg).dropna().to_numpy()
    fut = annual_series(future, agg).dropna().to_numpy()

    changes = np.empty(n_bootstrap)
    for i in range(n_bootstrap):
        hist_sample = rng.choice(hist, size=len(hist), replace=True)
        fut_sample = rng.choice(fut, size=len(fut), replace=True)
        changes[i] = fut_sample.mean() - hist_sample.mean()

    return {
        "variable": variable,
        "annual_aggregation": agg,
        "bootstrap_change_mean": float(changes.mean()),
        "bootstrap_change_ci05": float(np.quantile(changes, 0.05)),
        "bootstrap_change_ci95": float(np.quantile(changes, 0.95)),
    }
