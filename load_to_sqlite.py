"""
Day 2 - Load Cleaned Data into SQLite
Creates bluestock_mf.db using sql/schema.sql, then loads all cleaned/raw
datasets into their matching tables and verifies row counts.

Usage:
    python load_to_sqlite.py
"""

import os
import sqlite3
import pandas as pd
from sqlalchemy import create_engine

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
DB_PATH = os.path.join("data", "db", "bluestock_mf.db")
SCHEMA_PATH = os.path.join("sql", "schema.sql")


def apply_schema(db_path: str, schema_path: str):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        with open(schema_path) as f:
            conn.executescript(f.read())
    print(f"Schema applied to {db_path}")


def load_table(engine, csv_path: str, table_name: str, columns: list = None):
    if not os.path.exists(csv_path):
        print(f"  [SKIP] {csv_path} not found")
        return 0
    df = pd.read_csv(csv_path)
    if columns:
        df = df[[c for c in columns if c in df.columns]]
    df.to_sql(table_name, engine, if_exists="replace", index=False)
    print(f"  Loaded {len(df)} rows -> {table_name}")
    return len(df)


def main():
    apply_schema(DB_PATH, SCHEMA_PATH)
    engine = create_engine(f"sqlite:///{DB_PATH}")

    print("\nLoading tables...")
    counts = {}
    counts["dim_fund"] = load_table(
        engine, os.path.join(RAW_DIR, "01_fund_master.csv"), "dim_fund"
    )
    counts["fact_nav"] = load_table(
        engine, os.path.join(PROCESSED_DIR, "clean_nav.csv"), "fact_nav"
    )
    counts["fact_transactions"] = load_table(
        engine, os.path.join(PROCESSED_DIR, "clean_transactions.csv"), "fact_transactions"
    )
    counts["fact_performance"] = load_table(
        engine, os.path.join(PROCESSED_DIR, "clean_performance.csv"), "fact_performance"
    )
    counts["fact_aum"] = load_table(
        engine, os.path.join(RAW_DIR, "03_aum_by_fund_house.csv"), "fact_aum"
    )
    counts["fact_portfolio"] = load_table(
        engine, os.path.join(RAW_DIR, "09_portfolio_holdings.csv"), "fact_portfolio"
    )
    counts["fact_sip_industry"] = load_table(
        engine, os.path.join(RAW_DIR, "04_monthly_sip_inflows.csv"), "fact_sip_industry"
    )

    # Verify row counts match source CSVs
    print("\nVerifying row counts against source files...")
    verify_pairs = [
        ("dim_fund", os.path.join(RAW_DIR, "01_fund_master.csv")),
        ("fact_transactions", os.path.join(PROCESSED_DIR, "clean_transactions.csv")),
        ("fact_aum", os.path.join(RAW_DIR, "03_aum_by_fund_house.csv")),
        ("fact_portfolio", os.path.join(RAW_DIR, "09_portfolio_holdings.csv")),
        ("fact_sip_industry", os.path.join(RAW_DIR, "04_monthly_sip_inflows.csv")),
    ]
    with sqlite3.connect(DB_PATH) as conn:
        for table, source_csv in verify_pairs:
            if not os.path.exists(source_csv):
                continue
            db_count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            source_count = len(pd.read_csv(source_csv))
            match = "OK" if db_count == source_count else "MISMATCH"
            print(f"  {table}: db={db_count}, source={source_count} [{match}]")

    print(f"\nDatabase ready at {DB_PATH}")


if __name__ == "__main__":
    main()
