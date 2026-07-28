"""
Day 1 - Data Ingestion
Loads the 10 provided Bluestock MF Capstone CSV datasets from data/raw,
prints .shape, .dtypes, .head() for each, and flags dataset-specific
anomalies based on the known schema (Appendix, Bluestock capstone spec).

Usage:
    Drop the 10 provided CSVs into data/raw/ (keep the 01_.. -> 10_.. prefixes),
    then run:
        python data_ingestion.py
"""

import os
import pandas as pd

RAW_DATA_DIR = os.path.join("data", "raw")
SUMMARY_LOG = []

# Exact filenames from the capstone dataset inventory
DATASET_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def load_csv(name: str, raw_dir: str) -> pd.DataFrame | None:
    path = os.path.join(raw_dir, name)
    if not os.path.exists(path):
        print(f"[MISSING] {name} not found in {raw_dir}")
        SUMMARY_LOG.append(f"[{name}] MISSING - file not found")
        return None
    try:
        return pd.read_csv(path)
    except Exception as e:
        print(f"[ERROR] Failed to load {name}: {e}")
        SUMMARY_LOG.append(f"[{name}] ERROR - could not be parsed ({e})")
        return None


def generic_anomaly_checks(df: pd.DataFrame) -> list:
    anomalies = []
    null_counts = df.isnull().sum()
    cols_with_nulls = null_counts[null_counts > 0]
    if not cols_with_nulls.empty:
        anomalies.append(f"Missing values: {dict(cols_with_nulls)}")
    dup_count = df.duplicated().sum()
    if dup_count > 0:
        anomalies.append(f"{dup_count} duplicate row(s)")
    if df.empty:
        anomalies.append("DataFrame is empty")
    return anomalies


def dataset_specific_checks(name: str, df: pd.DataFrame) -> list:
    """Checks tailored to the known schema for each of the 10 files."""
    anomalies = []

    if name == "01_fund_master.csv":
        if "amfi_code" in df.columns and df["amfi_code"].duplicated().any():
            anomalies.append("Duplicate amfi_code values in fund master")
        if "expense_ratio_pct" in df.columns:
            bad = df[(df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]
            if not bad.empty:
                anomalies.append(f"{len(bad)} row(s) with expense_ratio_pct outside 0.1-2.5% range")

    elif name == "02_nav_history.csv":
        if "nav" in df.columns:
            bad = df[df["nav"] <= 0]
            if not bad.empty:
                anomalies.append(f"{len(bad)} row(s) with nav <= 0")
        if "amfi_code" in df.columns:
            anomalies.append(f"{df['amfi_code'].nunique()} unique amfi_code values in NAV history")

    elif name == "04_monthly_sip_inflows.csv":
        if "sip_inflow_crore" in df.columns:
            bad = df[df["sip_inflow_crore"] < 0]
            if not bad.empty:
                anomalies.append(f"{len(bad)} row(s) with negative sip_inflow_crore")

    elif name == "07_scheme_performance.csv":
        if "sharpe_ratio" in df.columns:
            neg = df[df["sharpe_ratio"] < 0]
            if not neg.empty:
                anomalies.append(f"{len(neg)} fund(s) with negative Sharpe ratio")

    elif name == "08_investor_transactions.csv":
        if "amount_inr" in df.columns:
            bad = df[df["amount_inr"] <= 0]
            if not bad.empty:
                anomalies.append(f"{len(bad)} row(s) with amount_inr <= 0")
        if "kyc_status" in df.columns:
            pending = (df["kyc_status"] == "Pending").sum()
            anomalies.append(f"{pending} transaction(s) with KYC status 'Pending'")

    return anomalies


def inspect_dataframe(name: str, df: pd.DataFrame) -> None:
    print("=" * 80)
    print(f"FILE: {name}")
    print("=" * 80)
    print(f"\nShape: {df.shape}")
    print("\nDtypes:")
    print(df.dtypes)
    print("\nHead:")
    print(df.head())

    anomalies = generic_anomaly_checks(df) + dataset_specific_checks(name, df)

    if anomalies:
        print("\nAnomalies detected:")
        for a in anomalies:
            print(f"  - {a}")
        SUMMARY_LOG.append(f"[{name}] " + "; ".join(anomalies))
    else:
        print("\nNo anomalies detected.")
        SUMMARY_LOG.append(f"[{name}] No anomalies detected.")
    print()


def write_summary(log_lines: list, out_path: str = os.path.join("reports", "day1_data_quality_summary.md")) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        f.write("# Day 1 - Data Quality Summary\n\n")
        for line in log_lines:
            f.write(f"- {line}\n")
    print(f"\nData quality summary written to {out_path}")


def main():
    for name in DATASET_FILES:
        df = load_csv(name, RAW_DATA_DIR)
        if df is not None:
            inspect_dataframe(name, df)
    write_summary(SUMMARY_LOG)


if __name__ == "__main__":
    main()
