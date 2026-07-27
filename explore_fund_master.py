"""
Day 1 - Explore Fund Master
Prints unique fund houses, categories, sub-categories, and risk grades from the
fund master CSV, and inspects AMFI scheme code structure.

Expects a fund master file in data/raw/ whose filename contains "fund_master"
(case-insensitive). Adjust FUND_MASTER_FILE below if your file is named
differently, or column names if they don't match your dataset.

Usage:
    python explore_fund_master.py
"""

import os
import glob
import pandas as pd

RAW_DATA_DIR = os.path.join("data", "raw")

# Common column name candidates - adjust to match your actual fund_master.csv
CANDIDATE_COLUMNS = {
    "fund_house": ["fund_house", "amc", "amc_name", "fund_house_name"],
    "category": ["category", "scheme_category", "fund_category"],
    "sub_category": ["sub_category", "subcategory", "scheme_sub_category"],
    "risk_grade": ["risk_grade", "risk", "risk_level", "riskometer"],
    "scheme_code": ["scheme_code", "amfi_code", "amfi_scheme_code", "code"],
}


def find_fund_master_file(raw_dir: str) -> str | None:
    matches = glob.glob(os.path.join(raw_dir, "*fund*master*.csv")) + \
              glob.glob(os.path.join(raw_dir, "*fund_master*.csv"))
    return matches[0] if matches else None


def resolve_column(df: pd.DataFrame, candidates: list) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return None


def main():
    fund_master_path = find_fund_master_file(RAW_DATA_DIR)

    if not fund_master_path:
        print(f"No fund master CSV found in '{RAW_DATA_DIR}'.")
        print("Drop your fund_master.csv there (or rename this script's search pattern) and re-run.")
        return

    print(f"Loading fund master file: {fund_master_path}\n")
    df = pd.read_csv(fund_master_path)

    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}\n")

    for label, candidates in CANDIDATE_COLUMNS.items():
        col = resolve_column(df, candidates)
        if col is None:
            print(f"[{label}] -> no matching column found (checked {candidates})\n")
            continue

        uniques = df[col].dropna().unique()
        print(f"[{label}] (column: '{col}') - {len(uniques)} unique values:")
        for val in sorted(map(str, uniques)):
            print(f"  - {val}")
        print()

    # AMFI scheme code structure notes
    code_col = resolve_column(df, CANDIDATE_COLUMNS["scheme_code"])
    if code_col:
        codes = df[code_col].dropna().astype(str)
        lengths = codes.str.len().value_counts().sort_index()
        print("AMFI scheme code structure:")
        print(f"  Total codes: {len(codes)}")
        print(f"  Code length distribution: {dict(lengths)}")
        print(f"  All numeric: {codes.str.isnumeric().all()}")
        print(f"  Sample codes: {codes.head(10).tolist()}")


if __name__ == "__main__":
    main()
