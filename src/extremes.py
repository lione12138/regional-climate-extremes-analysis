"""Extreme value analysis helpers for daily precipitation."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def annual_maxima(series: pd.Series) -> pd.Series:
    """Return annual maximum daily precipitation."""
    maxima = series.resample("YE").max()
    maxima.index = maxima.index.year
    maxima.name = "annual_max_daily_precipitation"
    return maxima.dropna()


def fit_gev(maxima: pd.Series) -> dict:
    """Fit a Generalized Extreme Value distribution to annual maxima."""
    shape, loc, scale = stats.genextreme.fit(maxima.to_numpy())
    return {
        "shape_scipy": float(shape),
        "location": float(loc),
        "scale": float(scale),
    }


def return_levels(params: dict, return_periods: list[int]) -> pd.DataFrame:
    """Compute return levels from fitted GEV parameters."""
    shape = params["shape_scipy"]
    loc = params["location"]
    scale = params["scale"]
    rows = []
    for period in return_periods:
        probability = 1.0 - 1.0 / period
        level = stats.genextreme.ppf(probability, shape, loc=loc, scale=scale)
        rows.append({"return_period_years": period, "return_level_mm_day": float(level)})
    return pd.DataFrame(rows)


def bootstrap_return_levels(
    maxima: pd.Series,
    return_periods: list[int],
    n_bootstrap: int = 2000,
    random_seed: int = 42,
) -> pd.DataFrame:
    """Bootstrap confidence intervals for GEV return levels."""
    rng = np.random.default_rng(random_seed)
    values = maxima.to_numpy()
    rows = []

    estimates = {period: [] for period in return_periods}
    for _ in range(n_bootstrap):
        sample = rng.choice(values, size=len(values), replace=True)
        try:
            params = fit_gev(pd.Series(sample))
            levels = return_levels(params, return_periods)
        except Exception:
            continue
        for _, row in levels.iterrows():
            estimates[int(row["return_period_years"])].append(row["return_level_mm_day"])

    for period in return_periods:
        arr = np.asarray(estimates[period])
        rows.append(
            {
                "return_period_years": period,
                "return_level_ci05": float(np.quantile(arr, 0.05)),
                "return_level_ci95": float(np.quantile(arr, 0.95)),
                "n_bootstrap_success": int(arr.size),
            }
        )
    return pd.DataFrame(rows)


def compare_annual_maxima(historical: pd.Series, future: pd.Series) -> dict:
    """Compare historical and future annual maximum daily precipitation."""
    hist = historical.dropna()
    fut = future.dropna()
    mean_change = float(fut.mean() - hist.mean())
    return {
        "metric": "annual_max_daily_precipitation",
        "historical_period": "1990-2014",
        "future_period": "2071-2100",
        "historical_mean_mm_day": float(hist.mean()),
        "future_mean_mm_day": float(fut.mean()),
        "absolute_change_mm_day": mean_change,
        "relative_change_percent": float(mean_change / hist.mean() * 100.0),
        "historical_std_mm_day": float(hist.std()),
        "future_std_mm_day": float(fut.std()),
        "variance_ratio_future_over_historical": float(fut.var(ddof=1) / hist.var(ddof=1)),
        "welch_t_pvalue": float(stats.ttest_ind(fut, hist, equal_var=False).pvalue),
        "mann_whitney_pvalue": float(stats.mannwhitneyu(fut, hist, alternative="two-sided").pvalue),
        "levene_variance_pvalue": float(stats.levene(fut, hist, center="median").pvalue),
        "ks_distribution_pvalue": float(stats.ks_2samp(fut, hist).pvalue),
    }
