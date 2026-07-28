"""
Day 1 - Explore Fund Master
Loads 01_fund_master.csv and prints unique fund houses, categories,
sub-categories, and risk categories. Also inspects AMFI scheme code structure.

Usage:
    python explore_fund_master.py
"""

import os
import pandas as pd

FUND_MASTER_PATH = os.path.join("data", "raw", "01_fund_master.csv")


def main():
    if not os.path.exists(FUND_MASTER_PATH):
        print(f"'{FUND_MASTER_PATH}' not found. Add 01_fund_master.csv to data/raw/ and re-run.")
        return

    df = pd.read_csv(FUND_MASTER_PATH)
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}\n")

    for col in ["fund_house", "category", "sub_category", "risk_category", "sebi_category_code"]:
        if col not in df.columns:
            print(f"[{col}] -> column not found\n")
            continue
        uniques = sorted(df[col].dropna().unique().astype(str))
        print(f"[{col}] - {len(uniques)} unique value(s):")
        for val in uniques:
            print(f"  - {val}")
        print()

    if "amfi_code" in df.columns:
        codes = df["amfi_code"].dropna().astype(str)
        lengths = codes.str.len().value_counts().sort_index()
        print("AMFI scheme code structure:")
        print(f"  Total codes: {len(codes)}")
        print(f"  Code length distribution: {dict(lengths)}")
        print(f"  All numeric: {codes.str.isnumeric().all()}")
        print(f"  Sample codes: {codes.head(10).tolist()}")

    if "expense_ratio_pct" in df.columns:
        print(f"\nExpense ratio range: {df['expense_ratio_pct'].min()}% - {df['expense_ratio_pct'].max()}%")


if __name__ == "__main__":
    main()
