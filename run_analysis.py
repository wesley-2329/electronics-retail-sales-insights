"""Run the full analysis: load -> validate -> clean -> analyse -> save charts and tables.

Usage (from the project folder, with the virtual environment active):
    python run_analysis.py
Outputs go to reports/ (tables as CSV, charts as PNG, and a findings summary).
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import pandas as pd

from retail_insights import analysis, charts
from retail_insights.data import build_sales_table, load_tables, validate

REPORTS = Path(__file__).resolve().parent / "reports"
FIGURES = REPORTS / "figures"
TABLES = REPORTS / "tables"


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.float_format", lambda v: f"{v:,.2f}")

    print("1/4 Loading data ...")
    tables = load_tables()

    print("2/4 Data-quality checks ...")
    quality = validate(tables)
    print(quality.to_string(index=False))
    quality.to_csv(TABLES / "data_quality_checks.csv", index=False)

    print("3/4 Building clean sales table and running analysis ...")
    df = build_sales_table(tables)
    results = {
        "kpis": analysis.kpis(df).to_frame("value"),
        "yearly_performance": analysis.yearly_performance(df),
        "monthly_trend": analysis.monthly_trend(df),
        "seasonality": analysis.seasonality(df),
        "revenue_by_category": analysis.revenue_by(df, "CategoryName"),
        "revenue_by_customer_country": analysis.revenue_by(df, "Country"),
        "revenue_by_channel": analysis.revenue_by(df, "Channel"),
        "revenue_by_age_group": analysis.revenue_by(df, "AgeGroup"),
        "weekday_pattern": analysis.weekday_pattern(df),
        "top_products_by_revenue": analysis.top_products(df, "Revenue"),
        "top_products_by_units": analysis.top_products(df, "Quantity"),
        "bought_together_subcategory": analysis.bought_together(df, "SubCategoryName"),
        "customer_summary": analysis.customer_summary(df).to_frame("value"),
    }
    for name, table in results.items():
        table.to_csv(TABLES / f"{name}.csv", float_format="%.2f")  # 2 decimals: stable across pandas versions
        print(f"\n=== {name} ===\n{table.head(12).to_string()}")

    print("\n4/4 Saving charts ...")
    charts.monthly_trend(results["monthly_trend"], FIGURES / "01_monthly_revenue.png")
    charts.yearly_revenue(results["yearly_performance"], FIGURES / "02_yearly_revenue.png")
    charts.seasonality(results["seasonality"], FIGURES / "03_seasonality.png")
    charts.horizontal_bars(results["revenue_by_category"], "revenue", "Revenue by product category",
                           FIGURES / "04_revenue_by_category.png")
    charts.category_margin(results["revenue_by_category"], FIGURES / "05_category_margin.png")
    charts.horizontal_bars(results["revenue_by_customer_country"], "revenue", "Revenue by customer country",
                           FIGURES / "06_revenue_by_country.png")
    charts.weekday(results["weekday_pattern"], FIGURES / "07_weekday_orders.png")
    charts.pairs(results["bought_together_subcategory"], FIGURES / "08_bought_together.png")
    charts.horizontal_bars(results["top_products_by_revenue"].droplevel(1), "revenue",
                           "Top 10 products by revenue", FIGURES / "09_top_products.png")
    print(f"Done. Charts in {FIGURES.relative_to(REPORTS.parent)}, tables in {TABLES.relative_to(REPORTS.parent)}")


if __name__ == "__main__":
    main()
