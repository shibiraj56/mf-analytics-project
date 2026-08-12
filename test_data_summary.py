import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join("data", "db", "bluestock_mf.db")
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")

def inspect_all():
    print("=== DATABASE TABLES ===")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    print("Tables in SQLite:", tables)

    for t in tables:
        df = pd.read_sql_query(f"SELECT * FROM {t} LIMIT 5", conn)
        count = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"\nTable '{t}': {count} rows. Columns: {list(df.columns)}")

    print("\n=== KPI COMPUTATIONS ===")
    # Page 1 KPIs
    # AUM
    df_aum = pd.read_csv(os.path.join(RAW_DIR, "03_aum_by_fund_house.csv"))
    latest_aum_date = df_aum['date'].max()
    latest_aum = df_aum[df_aum['date'] == latest_aum_date]['aum_lakh_crore'].sum()
    print(f"Latest Total AUM ({latest_aum_date}): {latest_aum:.2f} Lakh Cr")

    # SIP Inflows
    df_sip = pd.read_csv(os.path.join(RAW_DIR, "04_monthly_sip_inflows.csv"))
    latest_sip_month = df_sip['month'].max()
    latest_sip = df_sip[df_sip['month'] == latest_sip_month]['sip_inflow_crore'].values[0]
    print(f"Latest Monthly SIP Inflow ({latest_sip_month}): ₹{latest_sip:,.0f} Cr")

    # Folios
    df_folios = pd.read_csv(os.path.join(RAW_DIR, "06_industry_folio_count.csv"))
    latest_folio_month = df_folios['month'].max()
    latest_folios = df_folios[df_folios['month'] == latest_folio_month]['total_folios_crore'].values[0]
    print(f"Latest Total Folios ({latest_folio_month}): {latest_folios:.2f} Cr")

    # Schemes
    df_schemes = pd.read_csv(os.path.join(RAW_DIR, "01_fund_master.csv"))
    print(f"Total Schemes in Fund Master: {len(df_schemes)}")

    # Category Inflows
    df_cat_inflow = pd.read_csv(os.path.join(RAW_DIR, "05_category_inflows.csv"))
    print(f"Category inflows shape: {df_cat_inflow.shape}")

    # Benchmark indices
    df_bm = pd.read_csv(os.path.join(RAW_DIR, "10_benchmark_indices.csv"))
    print(f"Benchmark indices shape: {df_bm.shape}, indices: {df_bm['index_name'].unique()}")

if __name__ == "__main__":
    inspect_all()
