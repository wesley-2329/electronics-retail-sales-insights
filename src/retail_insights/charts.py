"""Matplotlib charts. Each function draws one chart and saves it as a PNG."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to files; works without a display
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

BLUE, GREY, ORANGE = "#2B6CB0", "#A0AEC0", "#DD6B20"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
millions = mticker.FuncFormatter(lambda x, _: f"${x / 1e6:.1f}M")


def _finish(fig, ax, title: str, path: Path) -> Path:
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def monthly_trend(trend: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(11, 4.5))
    x = trend.index.to_timestamp()
    ax.plot(x, trend["revenue"], color=GREY, linewidth=1, label="Monthly revenue")
    ax.plot(x, trend["rolling_3m"], color=BLUE, linewidth=2.2, label="3-month average")
    ax.yaxis.set_major_formatter(millions)
    ax.legend(frameon=False)
    return _finish(fig, ax, "Monthly revenue", path)


def yearly_revenue(yearly: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(yearly.index.astype(str), yearly["revenue"], color=BLUE)
    for bar, growth in zip(bars, yearly["revenue_yoy_pct"]):
        if pd.notna(growth):
            ax.annotate(f"{growth:+.0f}%", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        ha="center", va="bottom", fontsize=9)
    ax.yaxis.set_major_formatter(millions)
    return _finish(fig, ax, "Revenue by year (label = growth vs previous year)", path)


def seasonality(season: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    colors = [ORANGE if v == season["avg_revenue"].max() else BLUE for v in season["avg_revenue"]]
    ax.bar([MONTHS[m - 1] for m in season.index], season["avg_revenue"], color=colors)
    ax.yaxis.set_major_formatter(millions)
    return _finish(fig, ax, "Average revenue by calendar month (complete years)", path)


def horizontal_bars(table: pd.DataFrame, value: str, title: str, path: Path, money: bool = True) -> Path:
    data = table[value].sort_values()
    fig, ax = plt.subplots(figsize=(9, 0.45 * len(data) + 1.5))
    ax.barh(data.index.astype(str), data.values, color=BLUE)
    if money:
        ax.xaxis.set_major_formatter(millions)
    return _finish(fig, ax, title, path)


def category_margin(cat: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.scatter(cat["revenue"], cat["margin_pct"], s=120, color=BLUE)
    for name, row in cat.iterrows():
        ax.annotate(name, (row["revenue"], row["margin_pct"]), textcoords="offset points", xytext=(6, 4), fontsize=9)
    ax.xaxis.set_major_formatter(millions)
    ax.set_xlabel("Revenue")
    ax.set_ylabel("Gross margin %")
    return _finish(fig, ax, "Category revenue vs margin", path)


def weekday(week: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar([d[:3] for d in week.index], week["orders"], color=BLUE)
    ax.set_ylabel("Average orders per day")
    return _finish(fig, ax, "Average daily orders by weekday", path)


def pairs(pairs_df: pd.DataFrame, path: Path) -> Path:
    labels = pairs_df["item_a"] + "  +  " + pairs_df["item_b"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(labels[::-1], pairs_df["orders"][::-1], color=BLUE)
    ax.set_xlabel("Orders containing both")
    return _finish(fig, ax, "Sub-categories most often bought together", path)
