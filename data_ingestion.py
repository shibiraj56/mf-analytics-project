"""
Day 1 - Data Ingestion
Loads all CSV datasets from data/raw, prints .shape, .dtypes, .head() for each,
and notes anomalies (missing values, duplicate rows, mixed types, etc.).

Usage:
    Drop your 10 provided CSV files into data/raw/, then run:
    python data_ingestion.py
"""

import os
import glob
import pandas as pd

RAW_DATA_DIR = os.path.join("data", "raw")
SUMMARY_LOG = []


def load_all_csvs(raw_dir: str) -> dict:
    """Load every CSV file in raw_dir into a dict of DataFrames keyed by filename."""
    csv_paths = sorted(glob.glob(os.path.join(raw_dir, "*.csv")))

    if not csv_paths:
        print(f"No CSV files found in '{raw_dir}'. Drop your 10 datasets there and re-run.")
        return {}

    dataframes = {}
    for path in csv_paths:
        name = os.path.basename(path)
        try:
            df = pd.read_csv(path)
            dataframes[name] = df
        except Exception as e:
            print(f"Failed to load {name}: {e}")
            SUMMARY_LOG.append(f"[ERROR] {name}: could not be parsed ({e})")

    return dataframes


def inspect_dataframe(name: str, df: pd.DataFrame) -> None:
    """Print shape, dtypes, head, and flag anomalies for a single DataFrame."""
    print("=" * 80)
    print(f"FILE: {name}")
    print("=" * 80)

    print(f"\nShape: {df.shape}")

    print("\nDtypes:")
    print(df.dtypes)

    print("\nHead:")
    print(df.head())

    anomalies = []

    null_counts = df.isnull().sum()
    cols_with_nulls = null_counts[null_counts > 0]
    if not cols_with_nulls.empty:
        anomalies.append(f"Missing values in columns: {dict(cols_with_nulls)}")

    dup_count = df.duplicated().sum()
    if dup_count > 0:
        anomalies.append(f"{dup_count} duplicate row(s) found")

    if df.empty:
        anomalies.append("DataFrame is empty")

    for col in df.columns:
        if df[col].dtype == object:
            sample = df[col].dropna().head(50)
            numeric_like = pd.to_numeric(sample, errors="coerce").notna().sum()
            if len(sample) > 0 and numeric_like / len(sample) > 0.8:
                anomalies.append(f"Column '{col}' looks numeric but is stored as text/object")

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
        if not log_lines:
            f.write("No files were processed.\n")
        for line in log_lines:
            f.write(f"- {line}\n")
    print(f"\nData quality summary written to {out_path}")


def main():
    dataframes = load_all_csvs(RAW_DATA_DIR)
    for name, df in dataframes.items():
        inspect_dataframe(name, df)
    write_summary(SUMMARY_LOG)


if __name__ == "__main__":
    main()
