"""Business questions answered with pandas. Every function takes the clean sales table."""
from __future__ import annotations

from collections import Counter
from itertools import combinations

import pandas as pd

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def kpis(df: pd.DataFrame) -> pd.Series:
    """Headline numbers for the whole period."""
    revenue = df["Revenue"].sum()
    orders = df["OrderKey"].nunique()
    return pd.Series({
        "Revenue (USD)": revenue,
        "Gross profit (USD)": df["Profit"].sum(),
        "Gross margin %": 100 * df["Profit"].sum() / revenue,
        "Orders": orders,
        "Order lines": len(df),
        "Units sold": df["Quantity"].sum(),
        "Customers": df["CustomerKey"].nunique(),
        "Products sold": df["ProductKey"].nunique(),
        "Average order value (USD)": revenue / orders,
        "First order": df["OrderDate"].min().date(),
        "Last order": df["OrderDate"].max().date(),
    })


def yearly_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue, profit, orders per year and year-over-year growth."""
    out = df.groupby("Year").agg(
        revenue=("Revenue", "sum"), profit=("Profit", "sum"),
        orders=("OrderKey", "nunique"), customers=("CustomerKey", "nunique"),
    )
    out["margin_pct"] = 100 * out["profit"] / out["revenue"]
    out["revenue_yoy_pct"] = 100 * out["revenue"].pct_change()
    return out


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue per calendar month with a 3-month rolling average."""
    out = df.groupby("YearMonth").agg(revenue=("Revenue", "sum"), orders=("OrderKey", "nunique"))
    out["rolling_3m"] = out["revenue"].rolling(3).mean()
    return out


def seasonality(df: pd.DataFrame) -> pd.DataFrame:
    """Average revenue per calendar month, using complete years only (so partial years don't skew it)."""
    months_per_year = df.groupby("Year")["Month"].nunique()
    full_years = months_per_year[months_per_year == 12].index
    full = df[df["Year"].isin(full_years)]
    per_month = full.groupby(["Year", "Month"])["Revenue"].sum().groupby("Month").mean()
    out = per_month.to_frame("avg_revenue")
    out["index_vs_avg"] = out["avg_revenue"] / out["avg_revenue"].mean()  # 1.0 = an average month
    return out


def revenue_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Revenue, profit, margin and share of total for any dimension (country, category, channel ...)."""
    out = df.groupby(column, observed=True).agg(
        revenue=("Revenue", "sum"), profit=("Profit", "sum"),
        orders=("OrderKey", "nunique"), units=("Quantity", "sum"),
    ).sort_values("revenue", ascending=False)
    out["margin_pct"] = 100 * out["profit"] / out["revenue"]
    out["share_pct"] = 100 * out["revenue"] / out["revenue"].sum()
    return out


def weekday_pattern(df: pd.DataFrame) -> pd.DataFrame:
    """Average orders and revenue per weekday."""
    daily = df.groupby(["OrderDate", "Weekday"]).agg(revenue=("Revenue", "sum"), orders=("OrderKey", "nunique"))
    out = daily.groupby("Weekday").mean().reindex(WEEKDAYS)
    return out


def top_products(df: pd.DataFrame, by: str = "Revenue", n: int = 10) -> pd.DataFrame:
    """Top products by revenue or by units ("Quantity")."""
    out = df.groupby(["ProductName", "CategoryName"]).agg(
        revenue=("Revenue", "sum"), units=("Quantity", "sum"), profit=("Profit", "sum"),
    )
    key = {"Revenue": "revenue", "Quantity": "units"}[by]
    return out.sort_values(key, ascending=False).head(n)


def bought_together(df: pd.DataFrame, level: str = "SubCategoryName", n: int = 10) -> pd.DataFrame:
    """Market-basket analysis: how often two items appear in the same order.

    support = share of multi-item orders that contain the pair.
    """
    baskets = df.groupby("OrderKey")[level].apply(lambda items: sorted(set(items)))
    baskets = baskets[baskets.str.len() > 1]
    pair_counts = Counter()
    for items in baskets:
        pair_counts.update(combinations(items, 2))
    rows = [(a, b, count, 100 * count / len(baskets)) for (a, b), count in pair_counts.most_common(n)]
    return pd.DataFrame(rows, columns=["item_a", "item_b", "orders", "support_pct"])


def customer_summary(df: pd.DataFrame) -> pd.Series:
    """Repeat-purchase rate and how concentrated revenue is among customers (Pareto)."""
    per_customer = df.groupby("CustomerKey").agg(revenue=("Revenue", "sum"), orders=("OrderKey", "nunique"))
    ranked = per_customer["revenue"].sort_values(ascending=False)
    top20 = ranked.head(int(len(ranked) * 0.2)).sum() / ranked.sum()
    return pd.Series({
        "Customers": len(per_customer),
        "Repeat customers %": 100 * (per_customer["orders"] > 1).mean(),
        "Average orders per customer": per_customer["orders"].mean(),
        "Revenue share of top 20% customers %": 100 * top20,
        "Average revenue per customer (USD)": per_customer["revenue"].mean(),
    })
