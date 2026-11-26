"""Load the Contoso retail data and turn it into one clean, analysis-ready table.

Steps
-----
1. ``ensure_extracted``  – unpack data/raw/contoso-v2-csv-100k.7z (downloads it first if missing).
2. ``load_tables``       – read the five CSV tables we need.
3. ``validate``          – data-quality checks (nulls, duplicates, bad values, orphan keys).
4. ``build_sales_table`` – join the tables and add revenue, cost, profit and date features.
"""
from __future__ import annotations

import urllib.request
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
ARCHIVE = RAW_DIR / "contoso-v2-csv-100k.7z"
EXTRACT_DIR = RAW_DIR / "csv-100k"
ARCHIVE_URL = (
    "https://github.com/sql-bi/Contoso-Data-Generator-V2-Data/"
    "releases/download/ready-to-use-data/csv-100k.7z"
)
ONLINE_STORE_KEY = 999999  # Contoso uses this store key for online orders


def ensure_extracted() -> Path:
    """Make sure the CSV files exist; download and/or unzip the archive if needed."""
    if (EXTRACT_DIR / "sales.csv").exists():
        return EXTRACT_DIR
    if not ARCHIVE.exists():
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Downloading dataset from {ARCHIVE_URL} ...")
        urllib.request.urlretrieve(ARCHIVE_URL, ARCHIVE)
    import py7zr  # imported here so the rest of the module works without it

    with py7zr.SevenZipFile(ARCHIVE) as archive:
        archive.extractall(EXTRACT_DIR)
    return EXTRACT_DIR


def load_tables() -> dict[str, pd.DataFrame]:
    """Read the tables used in the analysis. Customer PII-style columns are not loaded."""
    folder = ensure_extracted()
    return {
        "sales": pd.read_csv(folder / "sales.csv", parse_dates=["OrderDate", "DeliveryDate"]),
        "product": pd.read_csv(folder / "product.csv"),
        "store": pd.read_csv(folder / "store.csv"),
        "customer": pd.read_csv(
            folder / "customer.csv",
            usecols=["CustomerKey", "Gender", "Continent", "Country", "Birthday"],
            parse_dates=["Birthday"],
        ),
    }


def validate(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Run data-quality checks and return one row per check with the number of problem rows."""
    s, p, c, st = tables["sales"], tables["product"], tables["customer"], tables["store"]
    checks = {
        "sales rows": len(s),
        "missing values in sales": int(s.isna().sum().sum()),
        "duplicate order lines (OrderKey + LineNumber)": int(s.duplicated(["OrderKey", "LineNumber"]).sum()),
        "quantity <= 0": int((s["Quantity"] <= 0).sum()),
        "net price <= 0": int((s["NetPrice"] <= 0).sum()),
        "net price above list price": int((s["NetPrice"] > s["UnitPrice"] + 1e-9).sum()),
        "delivered before ordered": int((s["DeliveryDate"] < s["OrderDate"]).sum()),
        "unknown product keys": int((~s["ProductKey"].isin(p["ProductKey"])).sum()),
        "unknown customer keys": int((~s["CustomerKey"].isin(c["CustomerKey"])).sum()),
        "unknown store keys": int((~s["StoreKey"].isin(st["StoreKey"])).sum()),
    }
    return pd.DataFrame({"check": list(checks), "rows": list(checks.values())})


def build_sales_table(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Join sales to product, store and customer and add the measures used everywhere else.

    All money columns in the source are in USD; ``ExchangeRate`` is only needed for local currency.
    """
    s = tables["sales"].copy()

    # Cleaning: drop exact duplicate lines and lines that cannot be valid sales.
    s = s.drop_duplicates(["OrderKey", "LineNumber"])
    s = s[(s["Quantity"] > 0) & (s["NetPrice"] > 0)]

    product_cols = ["ProductKey", "ProductName", "Brand", "CategoryName", "SubCategoryName"]
    store = tables["store"][["StoreKey", "CountryName", "State"]].rename(
        columns={"CountryName": "StoreCountry", "State": "StoreState"}
    )
    df = (
        s.merge(tables["product"][product_cols], on="ProductKey", how="left")
        .merge(store, on="StoreKey", how="left")
        .merge(tables["customer"], on="CustomerKey", how="left")
    )

    # Measures
    df["Revenue"] = df["Quantity"] * df["NetPrice"]
    df["Cost"] = df["Quantity"] * df["UnitCost"]
    df["Profit"] = df["Revenue"] - df["Cost"]
    df["Discount"] = df["Quantity"] * (df["UnitPrice"] - df["NetPrice"])

    # Date features
    df["Year"] = df["OrderDate"].dt.year
    df["Month"] = df["OrderDate"].dt.month
    df["YearMonth"] = df["OrderDate"].dt.to_period("M")
    df["Weekday"] = df["OrderDate"].dt.day_name()
    df["DeliveryDays"] = (df["DeliveryDate"] - df["OrderDate"]).dt.days

    # Channel and customer features
    df["Channel"] = df["StoreKey"].eq(ONLINE_STORE_KEY).map({True: "Online", False: "Physical store"})
    df["CustomerAge"] = (df["OrderDate"] - df["Birthday"]).dt.days // 365
    df["AgeGroup"] = pd.cut(
        df["CustomerAge"], bins=[0, 24, 34, 44, 54, 64, 120],
        labels=["<25", "25-34", "35-44", "45-54", "55-64", "65+"],
    )
    return df
