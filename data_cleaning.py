"""
Day 2 - Data Cleaning
Cleans nav_history, investor_transactions, and scheme_performance and writes
the cleaned CSVs to data/processed/.

Usage:
    python data_cleaning.py
"""

import os
import pandas as pd
import numpy as np

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")

LOG = []


def log(msg: str):
    print(msg)
    LOG.append(msg)


def clean_nav_history() -> pd.DataFrame:
    path = os.path.join(RAW_DIR, "02_nav_history.csv")
    df = pd.read_csv(path)

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["amfi_code", "date"])

    before = len(df)
    df = df.drop_duplicates(subset=["amfi_code", "date"])
    log(f"nav_history: removed {before - len(df)} duplicate (amfi_code, date) row(s)")

    # Reindex each scheme to a full business-day calendar and forward-fill NAV
    # so weekends/holidays don't leave gaps.
    filled_frames = []
    for code, group in df.groupby("amfi_code"):
        group = group.set_index("date").sort_index()
        full_range = pd.date_range(group.index.min(), group.index.max(), freq="B")
        group = group.reindex(full_range)
        group["amfi_code"] = code
        group["nav"] = group["nav"].ffill()
        group.index.name = "date"
        filled_frames.append(group.reset_index())

    df = pd.concat(filled_frames, ignore_index=True)

    invalid_nav = df[df["nav"] <= 0]
    if not invalid_nav.empty:
        log(f"nav_history: dropping {len(invalid_nav)} row(s) with nav <= 0")
        df = df[df["nav"] > 0]

    df["daily_return_pct"] = df.groupby("amfi_code")["nav"].pct_change() * 100

    log(f"nav_history: final shape {df.shape}")
    return df[["amfi_code", "date", "nav", "daily_return_pct"]]


def clean_investor_transactions() -> pd.DataFrame:
    path = os.path.join(RAW_DIR, "08_investor_transactions.csv")
    df = pd.read_csv(path)

    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    bad_dates = df["transaction_date"].isna().sum()
    if bad_dates:
        log(f"investor_transactions: dropping {bad_dates} row(s) with unparseable dates")
        df = df.dropna(subset=["transaction_date"])

    # Standardise transaction_type values
    df["transaction_type"] = df["transaction_type"].astype(str).str.strip().str.title()
    valid_types = {"Sip", "Lumpsum", "Redemption"}
    normalize_map = {"Sip": "SIP", "Lumpsum": "Lumpsum", "Redemption": "Redemption"}
    unrecognized = df[~df["transaction_type"].isin(valid_types)]
    if not unrecognized.empty:
        log(f"investor_transactions: {len(unrecognized)} row(s) with unrecognized transaction_type "
            f"({unrecognized['transaction_type'].unique().tolist()}) - kept as-is")
    df["transaction_type"] = df["transaction_type"].map(normalize_map).fillna(df["transaction_type"])

    before = len(df)
    df = df[df["amount_inr"] > 0]
    log(f"investor_transactions: dropped {before - len(df)} row(s) with amount_inr <= 0")

    # Validate KYC status enum
    valid_kyc = {"Verified", "Pending"}
    bad_kyc = df[~df["kyc_status"].isin(valid_kyc)]
    if not bad_kyc.empty:
        log(f"investor_transactions: {len(bad_kyc)} row(s) with unexpected kyc_status values")

    log(f"investor_transactions: final shape {df.shape}")
    return df


def clean_scheme_performance() -> pd.DataFrame:
    path = os.path.join(RAW_DIR, "07_scheme_performance.csv")
    df = pd.read_csv(path)

    return_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
                   "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct"]
    for col in return_cols:
        if col in df.columns:
            non_numeric = pd.to_numeric(df[col], errors="coerce").isna() & df[col].notna()
            if non_numeric.any():
                log(f"scheme_performance: {non_numeric.sum()} non-numeric value(s) in '{col}'")
            df[col] = pd.to_numeric(df[col], errors="coerce")

    neg_sharpe = df[df["sharpe_ratio"] < 0]
    if not neg_sharpe.empty:
        log(f"scheme_performance: flagged {len(neg_sharpe)} fund(s) with negative Sharpe ratio "
            f"({neg_sharpe['scheme_name'].tolist()})")

    out_of_range = df[(df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]
    if not out_of_range.empty:
        log(f"scheme_performance: {len(out_of_range)} fund(s) with expense_ratio_pct outside 0.1-2.5%")

    log(f"scheme_performance: final shape {df.shape}")
    return df


def main():
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    nav_clean = clean_nav_history()
    nav_clean.to_csv(os.path.join(PROCESSED_DIR, "clean_nav.csv"), index=False)

    tx_clean = clean_investor_transactions()
    tx_clean.to_csv(os.path.join(PROCESSED_DIR, "clean_transactions.csv"), index=False)

    perf_clean = clean_scheme_performance()
    perf_clean.to_csv(os.path.join(PROCESSED_DIR, "clean_performance.csv"), index=False)

    log("\nAll cleaned files written to data/processed/")

    with open(os.path.join("reports", "day2_cleaning_log.md"), "w") as f:
        f.write("# Day 2 - Data Cleaning Log\n\n")
        for line in LOG:
            f.write(f"- {line}\n")


if __name__ == "__main__":
    main()
