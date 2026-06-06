"""Shared plotting utilities for the project."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def set_style() -> None:
    """Apply a clean matplotlib style for report figures."""
    plt.rcParams.update(
        {
            "figure.dpi": 140,
            "savefig.dpi": 220,
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "legend.frameon": False,
        }
    )


def savefig(path) -> None:
    """Save and close the current figure."""
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()


def plot_annual_comparison(hist: pd.Series, fut: pd.Series, variable: str, ylabel: str, path) -> None:
    """Plot annual historical and future aggregates."""
    set_style()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(hist.index.year, hist.values, marker="o", linewidth=1.5, label="Historical")
    ax.plot(fut.index.year, fut.values, marker="o", linewidth=1.5, label="SSP3-7.0")
    ax.axhline(hist.mean(), color="#2f6f8f", linestyle="--", linewidth=1, label="Historical mean")
    ax.axhline(fut.mean(), color="#b24745", linestyle="--", linewidth=1, label="Future mean")
    ax.set_title(f"Annual {variable} comparison")
    ax.set_xlabel("Year")
    ax.set_ylabel(ylabel)
    ax.legend(ncol=2)
    savefig(path)


def plot_monthly_climatology(climatology: pd.DataFrame, variable: str, ylabel: str, path) -> None:
    """Plot monthly climatologies for historical and future periods."""
    set_style()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    colors = {"Historical": "#2f6f8f", "SSP3-7.0": "#b24745"}
    for period, group in climatology.groupby("period"):
        group = group.sort_values("month")
        label = "Historical" if "1990" in period else "SSP3-7.0"
        ax.plot(group["month"], group["mean"], marker="o", linewidth=1.8, label=label, color=colors[label])
        ax.fill_between(group["month"], group["p10"], group["p90"], color=colors[label], alpha=0.15)
    ax.set_title(f"Monthly {variable} climatology")
    ax.set_xlabel("Month")
    ax.set_ylabel(ylabel)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTH_LABELS)
    ax.legend()
    savefig(path)


def plot_monthly_climatology_with_difference(climatology: pd.DataFrame, variable: str, ylabel: str, path) -> None:
    """Plot monthly climatologies and future-minus-historical differences."""
    set_style()
    fig, (ax, diff_ax) = plt.subplots(
        2,
        1,
        figsize=(8, 5.2),
        gridspec_kw={"height_ratios": [3.0, 1.15], "hspace": 0.12},
        sharex=True,
    )
    colors = {"Historical": "#2f6f8f", "SSP3-7.0": "#b24745"}
    means = {}
    for period, group in climatology.groupby("period"):
        group = group.sort_values("month")
        label = "Historical" if "1990" in period else "SSP3-7.0"
        means[label] = group.set_index("month")["mean"]
        ax.plot(group["month"], group["mean"], marker="o", linewidth=1.8, label=label, color=colors[label])
        ax.fill_between(group["month"], group["p10"], group["p90"], color=colors[label], alpha=0.14)

    diff = means["SSP3-7.0"] - means["Historical"]
    bar_colors = ["#b24745" if value >= 0 else "#2f6f8f" for value in diff]
    diff_ax.axhline(0, color="#202020", linewidth=0.9)
    diff_ax.bar(diff.index, diff.values, color=bar_colors, alpha=0.78, width=0.58)

    ax.set_title(f"Monthly {variable} climatology")
    ax.set_ylabel(ylabel)
    ax.legend(loc="upper right")
    diff_ax.set_ylabel("Future -\nhistorical")
    diff_ax.set_xlabel("Month")
    diff_ax.set_xticks(range(1, 13))
    diff_ax.set_xticklabels(MONTH_LABELS)
    savefig(path)


def plot_distribution(hist: pd.Series, fut: pd.Series, variable: str, xlabel: str, path) -> None:
    """Plot daily-value distributions."""
    set_style()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bins = 45
    ax.hist(hist.dropna(), bins=bins, density=True, alpha=0.45, label="Historical", color="#2f6f8f")
    ax.hist(fut.dropna(), bins=bins, density=True, alpha=0.45, label="SSP3-7.0", color="#b24745")
    ax.set_title(f"Daily {variable} distribution")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Density")
    ax.legend()
    savefig(path)


def plot_return_levels(levels: pd.DataFrame, path) -> None:
    """Plot GEV return levels with confidence intervals."""
    set_style()
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    yerr = [
        levels["return_level_mm_day"] - levels["return_level_ci05"],
        levels["return_level_ci95"] - levels["return_level_mm_day"],
    ]
    ax.errorbar(
        levels["return_period_years"],
        levels["return_level_mm_day"],
        yerr=yerr,
        marker="o",
        capsize=4,
        color="#6b5b95",
    )
    ax.set_xscale("log")
    ax.set_xticks(levels["return_period_years"])
    ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
    ax.set_title("Projected precipitation return levels, 2071-2100")
    ax.set_xlabel("Return period (years)")
    ax.set_ylabel("Daily precipitation (mm/day)")
    savefig(path)


def plot_gev_fit_diagnostic(maxima: pd.Series, x_values, pdf_values, params: dict, path) -> None:
    """Plot annual maxima histogram with fitted GEV density."""
    set_style()
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.hist(maxima.values, bins=9, density=True, alpha=0.42, color="#2f6f8f", label="Annual maxima")
    ax.plot(x_values, pdf_values, color="#6b5b95", linewidth=2.2, label="Fitted GEV")
    ax.axvline(maxima.mean(), color="#b24745", linestyle="--", linewidth=1.4, label="Sample mean")
    ax.set_title("GEV fit to annual maximum daily precipitation, 2071-2100")
    ax.set_xlabel("Annual maximum daily precipitation (mm/day)")
    ax.set_ylabel("Density")
    ax.legend()
    text = (
        f"shape = {params['shape_scipy']:.3f}\n"
        f"location = {params['location']:.2f}\n"
        f"scale = {params['scale']:.2f}"
    )
    ax.text(
        0.98,
        0.92,
        text,
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#d8dce3"},
    )
    savefig(path)


def plot_annual_maxima_boxplot(historical: pd.Series, future: pd.Series, path) -> None:
    """Plot historical and future annual maximum daily precipitation."""
    set_style()
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    data = [historical.dropna().values, future.dropna().values]
    colors = ["#2f6f8f", "#b24745"]
    bp = ax.boxplot(
        data,
        patch_artist=True,
        widths=0.42,
        labels=["Historical\n1990-2014", "Future\n2071-2100"],
        showfliers=False,
    )
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.28)
        patch.set_edgecolor(color)
        patch.set_linewidth(1.5)
    for element in ["whiskers", "caps", "medians"]:
        for line in bp[element]:
            line.set_color("#202020")
            line.set_linewidth(1.1)

    for i, values in enumerate(data, start=1):
        jitter = pd.Series(values).rank(method="first").to_numpy()
        jitter = (jitter - jitter.mean()) / max(len(values), 1) * 0.18
        ax.scatter(i + jitter, values, s=20, color=colors[i - 1], alpha=0.72, edgecolor="white", linewidth=0.35, zorder=3)

    hist_mean = historical.mean()
    fut_mean = future.mean()
    change = (fut_mean - hist_mean) / hist_mean * 100
    ax.text(
        0.98,
        0.94,
        f"Mean annual maximum: +{change:.1f}%",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=8.5,
        color="#202020",
        bbox={"boxstyle": "round,pad=0.22", "facecolor": "#fff7cc", "edgecolor": "#d8dce3"},
    )
    ax.set_title("Annual maximum daily precipitation")
    ax.set_ylabel("Precipitation (mm/day)")
    ax.set_xlabel("")
    savefig(path)


def plot_return_level_comparison(levels: pd.DataFrame, path) -> None:
    """Plot historical and future 10- and 20-year return levels."""
    set_style()
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    periods = [10, 20]
    hist = levels[(levels["period"] == "Historical") & (levels["return_period_years"].isin(periods))].sort_values("return_period_years")
    fut = levels[(levels["period"] == "Future") & (levels["return_period_years"].isin(periods))].sort_values("return_period_years")
    x = range(len(periods))
    width = 0.32
    ax.bar([v - width / 2 for v in x], hist["return_level_mm_day"], width=width, label="Historical", color="#2f6f8f", alpha=0.82)
    ax.bar([v + width / 2 for v in x], fut["return_level_mm_day"], width=width, label="Future", color="#b24745", alpha=0.82)
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"{p}-year" for p in periods])
    ax.set_ylabel("Return level (mm/day)")
    ax.set_title("GEV return levels")
    ax.legend()
    ymax = max(hist["return_level_mm_day"].max(), fut["return_level_mm_day"].max())
    ax.set_ylim(0, ymax * 1.25)
    for offset, group in [(-width / 2, hist), (width / 2, fut)]:
        for i, value in enumerate(group["return_level_mm_day"]):
            ax.text(i + offset, value + ymax * 0.025, f"{value:.1f}", ha="center", va="bottom", fontsize=9)
    savefig(path)
