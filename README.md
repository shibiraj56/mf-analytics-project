# Bluestock MF Capstone — Mutual Fund Analytics Platform

An end-to-end data engineering, ETL, analytics, and dashboard project for
Bluestock Fintech's Mutual Fund Analytics Platform, covering 40 real mutual
fund schemes, ~46,000 NAV records, ~32,000 investor transactions, and
industry-wide AUM/SIP/folio trends.

## Project overview

Built over a 7-day individual capstone:

| Day | Focus | Key outputs |
|---|---|---|
| 1 | Project setup + Data ingestion (ETL) | `data_ingestion.py`, `live_nav_fetch.py` |
| 2 | Data cleaning + SQL database design | `data_cleaning.py`, `sql/schema.sql`, `bluestock_mf.db` |
| 3 | Exploratory Data Analysis | `notebooks/EDA_Analysis.ipynb` (15+ charts) |
| 4 | Fund performance analytics | `notebooks/Performance_Analytics.ipynb`, `fund_scorecard.csv`, `alpha_beta.csv` |
| 5 | Dashboard development (Power BI) | `bluestock_mf_dashboard.pbix` |
| 6 | Advanced analytics + risk metrics | `notebooks/Advanced_Analytics.ipynb`, `recommender.py` |
| 7 | Final report + presentation + deployment | `Final_Report.pdf`, `Bluestock_MF_Presentation.pptx` |

## Folder structure
```
data/raw/          # 10 provided CSVs + fetched live NAV data
data/processed/     # cleaned NAV, transactions, performance CSVs
data/db/             # bluestock_mf.db (SQLite)
notebooks/            # EDA, performance, and advanced analytics notebooks
sql/                   # schema.sql, queries.sql
dashboard/               # bluestock_mf_dashboard.pbix
reports/                  # figures, data quality logs, query results
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Place the 10 provided CSVs (`01_fund_master.csv` through
`10_benchmark_indices.csv`) into `data/raw/` before running anything.

## Running the ETL pipeline

The full ETL + analytics pipeline can be run end to end with one command:

```bash
python run_pipeline.py
```

This runs, in order: data ingestion, live NAV fetch, fund master
exploration, AMFI code validation, data cleaning, SQLite load, and the 10
analytical SQL queries. If `mfapi.in` is slow or unavailable, skip the live
fetch step:

```bash
python run_pipeline.py --skip-fetch
```

Each script can also be run individually — see the docstring at the top of
each `.py` file for details.

## Running the notebooks

Open any notebook in VS Code (Python extension) or JupyterLab and Run All:

- `notebooks/EDA_Analysis.ipynb` — NAV trends, AUM growth, SIP inflows,
  investor demographics, geographic distribution, correlation matrix,
  sector allocation (15+ charts)
- `notebooks/Performance_Analytics.ipynb` — daily returns, CAGR, Sharpe,
  Sortino, Alpha/Beta vs Nifty 100, Max Drawdown, Fund Scorecard, benchmark
  comparison
- `notebooks/Advanced_Analytics.ipynb` — VaR/CVaR, rolling Sharpe, investor
  cohorts, SIP continuity/at-risk flagging, fund recommender, sector HHI

## Opening the dashboard

Open `dashboard/bluestock_mf_dashboard.pbix` in Power BI Desktop (free,
available from the Microsoft Store). It has 4 pages: Industry Overview,
Fund Performance, Investor Analytics, and SIP & Market Trends, with
drill-through from the fund table to a NAV detail page.

## Fund recommender

Standalone script — given an investor's risk appetite, returns the top 3
funds by Sharpe ratio within the matching risk grade:

```bash
python recommender.py                # prints recommendations for all 3 risk levels
python recommender.py --risk High     # prints recommendations for one level
```

## Dataset reference

See `data_dictionary.md` for full column-level documentation of every table.

## Data sources

All data is sourced from publicly available information published by AMFI
India, NSE, BSE, and mfapi.in. This project is for educational purposes
only and does not constitute financial advice.
