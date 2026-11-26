"""Small checks that the pipeline loads data correctly and the measures add up.
Run with:  pytest -q
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
import pytest

from retail_insights import analysis
from retail_insights.data import build_sales_table, load_tables, validate


@pytest.fixture(scope="module")
def tables():
    return load_tables()


@pytest.fixture(scope="module")
def df(tables):
    return build_sales_table(tables)


def test_data_quality_checks_pass(tables):
    quality = validate(tables).set_index("check")["rows"]
    assert quality["sales rows"] > 0
    assert (quality.drop("sales rows") == 0).all()


def test_join_keeps_every_sales_line(tables, df):
    assert len(df) == len(tables["sales"])
    assert df["CategoryName"].notna().all()


def test_profit_equals_revenue_minus_cost(df):
    assert (df["Profit"] - (df["Revenue"] - df["Cost"])).abs().max() < 1e-6


def test_category_shares_sum_to_100(df):
    shares = analysis.revenue_by(df, "CategoryName")["share_pct"]
    assert shares.sum() == pytest.approx(100)


def test_basket_pairs_are_sorted_and_distinct(df):
    pairs = analysis.bought_together(df, "SubCategoryName")
    assert (pairs["item_a"] != pairs["item_b"]).all()
    assert pairs["orders"].is_monotonic_decreasing
