import sqlite3
import pandas as pd
import os
import sys

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = os.path.join("data", "db", "bluestock_mf.db")
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")

conn = sqlite3.connect(DB_PATH)

print("=== PAGE 1 DATA ===")
df_aum = pd.read_csv(os.path.join(RAW_DIR, "03_aum_by_fund_house.csv"))
print("AUM by date total:\n", df_aum.groupby('date')['aum_lakh_crore'].sum())
print("\nAUM by AMC (latest date):\n", df_aum[df_aum['date'] == df_aum['date'].max()].sort_values(by='aum_lakh_crore', ascending=False))

df_sip = pd.read_csv(os.path.join(RAW_DIR, "04_monthly_sip_inflows.csv"))
print("\nSIP Inflows head:\n", df_sip.head())

df_folios = pd.read_csv(os.path.join(RAW_DIR, "06_industry_folio_count.csv"))
print("\nFolio count tail:\n", df_folios.tail())

print("\n=== PAGE 2 DATA ===")
df_perf = pd.read_sql_query("SELECT * FROM fact_performance", conn)
print("Performance summary:\n", df_perf[['scheme_name', 'return_3yr_pct', 'std_dev_ann_pct', 'aum_crore', 'fund_house', 'category', 'plan']].head(10))

df_nav = pd.read_sql_query("SELECT * FROM fact_nav WHERE amfi_code='125497'", conn)
print("\nHDFC Top 100 NAV head:\n", df_nav.head())

print("\n=== PAGE 3 DATA ===")
df_tx = pd.read_sql_query("SELECT * FROM fact_transactions", conn)
print("Transactions by state sum:\n", df_tx.groupby('state')['amount_inr'].sum().sort_values(ascending=False).head(10))
print("\nTransactions by type:\n", df_tx['transaction_type'].value_counts())
print("\nAvg SIP amount by age group:\n", df_tx[df_tx['transaction_type']=='SIP'].groupby('age_group')['amount_inr'].mean())
df_tx['month'] = pd.to_datetime(df_tx['transaction_date']).dt.to_period('M')
print("\nMonthly tx volume:\n", df_tx.groupby('month').size())

print("\n=== PAGE 4 DATA ===")
df_cat_inflow = pd.read_csv(os.path.join(RAW_DIR, "05_category_inflows.csv"))
print("Category inflows sample:\n", df_cat_inflow.head())
df_bm = pd.read_csv(os.path.join(RAW_DIR, "10_benchmark_indices.csv"))
print("Benchmark indices unique:", df_bm['index_name'].unique())
nifty = df_bm[df_bm['index_name'].str.contains('Nifty 50', case=False, na=False)]
print("Nifty 50 shape:", nifty.shape)
