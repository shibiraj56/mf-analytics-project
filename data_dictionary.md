# Data Dictionary — Bluestock MF Capstone

Documents all columns, types, and sources across the star schema loaded into
`data/db/bluestock_mf.db`.

## dim_fund
Source: `01_fund_master.csv` (40 rows)

| Column | Type | Description |
|---|---|---|
| amfi_code | TEXT (PK) | AMFI unique scheme code, e.g. 125497 = HDFC Top 100 Direct |
| fund_house | TEXT | AMC name |
| scheme_name | TEXT | Full official AMFI scheme name |
| category | TEXT | Equity / Debt |
| sub_category | TEXT | Large Cap / Mid Cap / Small Cap / Liquid / etc. |
| plan | TEXT | Regular or Direct |
| launch_date | TEXT | Fund launch date (YYYY-MM-DD) |
| benchmark | TEXT | Official benchmark index |
| expense_ratio_pct | REAL | Annual expense ratio (%) |
| exit_load_pct | REAL | Exit load (%) |
| min_sip_amount | INTEGER | Minimum SIP investment amount |
| min_lumpsum_amount | INTEGER | Minimum lumpsum investment amount |
| fund_manager | TEXT | Primary fund manager |
| risk_category | TEXT | SEBI risk category: Low / Moderate / High / Very High |
| sebi_category_code | TEXT | Internal code, e.g. EC01=Large Cap |

## fact_nav
Source: `02_nav_history.csv`, cleaned via `data_cleaning.py` → `data/processed/clean_nav.csv`

| Column | Type | Description |
|---|---|---|
| amfi_code | TEXT (FK -> dim_fund) | Scheme code |
| date | TEXT | NAV date (business days, forward-filled over holidays/weekends) |
| nav | REAL | NAV in Rs. |
| daily_return_pct | REAL | Day-over-day % change in NAV (computed) |

## fact_transactions
Source: `08_investor_transactions.csv`, cleaned → `data/processed/clean_transactions.csv`

| Column | Type | Description |
|---|---|---|
| investor_id | TEXT | Unique investor identifier |
| amfi_code | TEXT (FK -> dim_fund) | Fund the transaction was made in |
| transaction_date | TEXT | Date of transaction |
| transaction_type | TEXT | SIP / Lumpsum / Redemption (standardised) |
| amount_inr | INTEGER | Transaction amount in INR, validated > 0 |
| state | TEXT | Investor's state |
| city | TEXT | Investor's city |
| city_tier | TEXT | T30 or B30 (AMFI classification) |
| age_group | TEXT | Age bracket |
| gender | TEXT | Male / Female |
| annual_income_lakh | REAL | Annual income in Rs. lakh |
| payment_mode | TEXT | UPI / Net Banking / Mandate / Cheque |
| kyc_status | TEXT | Verified / Pending |

## fact_performance
Source: `07_scheme_performance.csv`, cleaned → `data/processed/clean_performance.csv`

| Column | Type | Description |
|---|---|---|
| amfi_code | TEXT (PK, FK -> dim_fund) | Scheme code |
| return_1yr_pct / return_3yr_pct / return_5yr_pct | REAL | Trailing returns |
| benchmark_3yr_pct | REAL | Benchmark 3yr CAGR |
| alpha | REAL | Return above benchmark |
| beta | REAL | Sensitivity to market |
| sharpe_ratio | REAL | Risk-adjusted return |
| sortino_ratio | REAL | Downside-risk-adjusted return |
| std_dev_ann_pct | REAL | Annualised standard deviation |
| max_drawdown_pct | REAL | Worst peak-to-trough decline |
| aum_crore | INTEGER | Scheme-level AUM in Rs. crore |
| expense_ratio_pct | REAL | Annual expense ratio (%) |
| morningstar_rating | INTEGER | 1-5 star rating |
| risk_grade | TEXT | Risk category |

## fact_aum
Source: `03_aum_by_fund_house.csv` (90 rows)

| Column | Type | Description |
|---|---|---|
| fund_house | TEXT | AMC name |
| date | TEXT | Quarter-end date |
| aum_lakh_crore | REAL | AUM in Rs. lakh crore |
| aum_crore | INTEGER | AUM in Rs. crore |
| num_schemes | INTEGER | Number of schemes under the AMC |

## fact_portfolio
Source: `09_portfolio_holdings.csv` (~320 rows)

| Column | Type | Description |
|---|---|---|
| amfi_code | TEXT (FK -> dim_fund) | Fund holding this stock |
| stock_symbol | TEXT | Stock ticker |
| stock_name | TEXT | Stock name |
| sector | TEXT | Sector classification |
| weight_pct | REAL | Weight in portfolio (%) |
| market_value_cr | REAL | Market value in Rs. crore |
| current_price_inr | REAL | Current stock price |
| portfolio_date | TEXT | As-of date |

## fact_sip_industry
Source: `04_monthly_sip_inflows.csv` (48 rows)

| Column | Type | Description |
|---|---|---|
| month | TEXT (PK) | YYYY-MM |
| sip_inflow_crore | INTEGER | Total SIP inflow (Rs. crore) |
| active_sip_accounts_crore | REAL | Active SIP accounts (crore) |
| new_sip_accounts_lakh | REAL | New SIP registrations (lakh) |
| sip_aum_lakh_crore | REAL | Total SIP AUM (Rs. lakh crore) |
| yoy_growth_pct | REAL | YoY growth % (null for first 12 months — no prior year) |

## Not yet loaded into SQLite (used directly from CSV where needed)
- `05_category_inflows.csv` — category-level monthly net inflows
- `06_industry_folio_count.csv` — quarterly industry folio counts
- `10_benchmark_indices.csv` — daily benchmark index closes (Nifty 50, etc.), used in Day 4 performance analytics
