# Electronics Retail Sales Insights

**End-to-end sales analytics in Python for a multi-country electronics retailer: data-quality checks, KPI reporting, growth and seasonality, category profitability, channel and country mix, customer concentration, and market-basket analysis.**

![Monthly revenue](reports/figures/01_monthly_revenue.png)

## Business problem

An electronics retailer sells computers, phones, TVs, cameras, appliances and media through 63 physical stores in 8 countries and an online store. Leadership wants to know:

- Is the business growing, and which months are strongest?
- Which categories and products earn the revenue and the profit?
- Which countries and channels matter most?
- How concentrated is revenue among customers?
- Which products are bought together, and could they be bundled?

## Dataset

[Contoso Data Generator V2](https://github.com/sql-bi/Contoso-Data-Generator-V2-Data) by SQLBI, MIT License. The 100k-customer CSV set is stored unchanged in `data/raw/`. Details and checksum are in [data/README.md](data/README.md).

| | |
|:--|:--|
| Sales lines / orders | 223,974 / 93,470 |
| Period | 2016-05-18 to 2025-12-31 |
| Customers who ordered / products sold | 52,189 / 2,517 |
| Countries / physical stores | 8 / 63 with sales, plus an online store |

> The data is **synthetic**: it is generated to behave like a real retailer, but it is not a real company's sales. The findings demonstrate the analysis method.

## Tech stack

Python 3 · pandas · NumPy · Matplotlib · Jupyter Notebook · pytest · VS Code

## Workflow

```
data/raw/*.7z ─► load_tables() ─► validate() ─► build_sales_table() ─► analysis.* ─► charts.* ─► reports/
                 read 4 tables     10 quality      join + Revenue,        KPIs, trends,    9 PNG       tables (CSV)
                                   checks          Cost, Profit, dates,   mix, basket      charts      + notebook
                                                   channel, age group
```

| Step | Method | Code |
|:--|:--|:--|
| Data quality | Missing values, duplicate lines, non-positive quantity or price, net price above list price, delivery before order, orphan product/customer/store keys | `data.validate` |
| Cleaning and feature engineering | Defensive filters, joins, `Revenue = Quantity × NetPrice`, Cost, Profit, Discount, year/month/weekday, delivery days, channel, age group (`pd.cut`) | `data.build_sales_table` |
| KPIs | Revenue, gross profit and margin, orders, units, customers, average order value | `analysis.kpis` |
| Trend analysis | Yearly revenue with YoY growth (`pct_change`), monthly revenue with 3-month rolling average | `analysis.yearly_performance`, `monthly_trend` |
| Seasonality | Average revenue per calendar month over complete years | `analysis.seasonality` |
| Segmentation and mix | Revenue, profit, margin and share by category, country, channel and age group | `analysis.revenue_by` |
| Product ranking | Top 10 by revenue vs by units | `analysis.top_products` |
| Customer analysis | Repeat-purchase rate, orders per customer, Pareto share of the top 20% | `analysis.customer_summary` |
| Market-basket analysis | Pair counts with `itertools.combinations` + `Counter`, support % | `analysis.bought_together` |
| Visualization | 9 Matplotlib charts | `charts.py` |

## Key findings (from the verified run)

| KPI | Value |
|:--|--:|
| Revenue | $218.8M |
| Gross profit / margin | $122.3M / 55.9% |
| Orders / average order value | 93,470 / $2,341 |

- **Growth is uneven.** Revenue peaked in **2023 at $43.8M** (+79% on 2022). It fell 31% in 2020 and 28% in 2024. Margin held at about 56% every year, so the swings come from volume, not price.
- **Seasonality:** February (1.39× an average month) and December (1.29×) are the strongest months. April (0.41×) is the weakest.
- **Computers bring 43% of revenue** ($94.3M). Cell phones are second (16.3%) but have one of the lowest margins (53.9%). Music, Movies and Audio Books has the highest margin (58.7%) on only 5.5% of revenue.
- **Volume is not value.** The top products by units include DVD storage binders that sell as many units as top desktop PCs but earn about 1% of their revenue.
- **The US brings 51% of revenue.** Germany, Canada and the UK bring about 11% each.
- **The online store brings 39.7% of revenue** on its own, compared with 60.3% for all 63 physical stores combined, at the same margin.
- **Saturday is the busiest day** (43.6 orders per day on average). Sunday is almost empty (4.4).
- **The top 20% of customers bring 57% of revenue.** 48.8% of customers bought more than once.
- **Bought together:** Movie DVDs pair most often with desktops (8.6% of multi-item orders) and smartphones (8.3%). Desktops + smartphones is the top pair of high-value items (4.4%).

### Recommendations

1. Protect computer availability and pricing, since computers are 43% of revenue and nearly all of the top 10 products.
2. Bundle media and accessories with desktops and phones to raise average order value.
3. Treat online as the flagship store. It is the largest single revenue source.
4. Build stock for February and December, and use promotions in March and April.
5. Run a loyalty programme for the top 20% of customers, who bring 57% of revenue.

## Charts

| | |
|:--:|:--:|
| ![Yearly revenue](reports/figures/02_yearly_revenue.png) | ![Seasonality](reports/figures/03_seasonality.png) |
| ![Category margin](reports/figures/05_category_margin.png) | ![Bought together](reports/figures/08_bought_together.png) |
| ![Revenue by country](reports/figures/06_revenue_by_country.png) | ![Weekday orders](reports/figures/07_weekday_orders.png) |

## Project structure

```
electronics-retail-sales-insights/
├── data/
│   ├── raw/contoso-v2-csv-100k.7z     dataset (MIT, SQLBI), unpacked automatically
│   ├── LICENSE-contoso-data.txt
│   └── README.md                      source, checksum, licence
├── src/retail_insights/
│   ├── data.py                        load, validate, clean, feature engineering
│   ├── analysis.py                    business questions
│   └── charts.py                      Matplotlib charts
├── notebooks/sales_insights.ipynb     narrative analysis with outputs
├── reports/figures/                   charts (PNG)
├── reports/tables/                    every result table (CSV)
├── tests/test_pipeline.py             pytest checks
├── run_analysis.py                    one-command run
├── requirements.txt
├── LICENSE                            MIT (code)
└── NOTICE.md                          data licence notice
```

## Run it on a Mac with VS Code

1. Check Python 3.10 or newer: `python3 --version`. If it's missing, install it from [python.org](https://www.python.org/downloads/macos/) or with `brew install python`.
2. In Terminal:
   ```bash
   git clone https://github.com/wesley-2329/electronics-retail-sales-insights.git
   cd electronics-retail-sales-insights
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python run_analysis.py      # about 5 seconds; writes reports/figures and reports/tables
   pytest -q                   # 5 tests
   code .                      # opens VS Code
   ```
3. In VS Code, install the suggested **Python** and **Jupyter** extensions. Open `notebooks/sales_insights.ipynb`, choose **Select Kernel → Python Environments → .venv**, then **Run All**.

## Acknowledgements

- Dataset: [Contoso Data Generator V2](https://github.com/sql-bi/Contoso-Data-Generator-V2-Data), © 2024 SQLBI, MIT License.
- The business questions were inspired by the open [Sales-Analysis-](https://github.com/ahmedmonged/Sales-Analysis-) project by Ahmed Monged. No code, text, data or assets from it are used here.

## License

Code: [MIT](LICENSE) © 2026 wesley-2329. Data: MIT © 2024 SQLBI.
