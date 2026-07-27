"""
Day 1 - Validate AMFI Codes
Confirms every scheme code in fund_master exists in nav_history, and writes a
short data quality summary.

Expects:
  - a fund master CSV in data/raw/ with a scheme-code-like column
  - one or more nav history CSVs in data/raw/ with a scheme-code-like column
    (this also picks up the files produced by live_nav_fetch.py)

Usage:
    python validate_amfi_codes.py
"""

import os
import glob
import pandas as pd

RAW_DATA_DIR = os.path.join("data", "raw")
REPORT_PATH = os.path.join("reports", "day1_amfi_validation_summary.md")

CODE_COLUMN_CANDIDATES = ["scheme_code", "amfi_code", "amfi_scheme_code", "code"]


def resolve_column(df: pd.DataFrame, candidates: list):
    for c in candidates:
        if c in df.columns:
            return c
    return None


def find_files(pattern: str) -> list:
    return sorted(glob.glob(os.path.join(RAW_DATA_DIR, pattern)))


def load_codes_from_files(paths: list) -> set:
    codes = set()
    for path in paths:
        try:
            df = pd.read_csv(path)
        except Exception:
            continue
        col = resolve_column(df, CODE_COLUMN_CANDIDATES)
        if col:
            codes.update(df[col].dropna().astype(str))
    return codes


def main():
    fund_master_paths = find_files("*fund*master*.csv")
    nav_paths = find_files("nav_*.csv") or find_files("*nav*history*.csv")

    if not fund_master_paths:
        print("No fund master CSV found in data/raw/. Nothing to validate.")
        return
    if not nav_paths:
        print("No NAV history CSVs found in data/raw/. Run live_nav_fetch.py first, "
              "or add your provided nav_history CSVs to data/raw/.")
        return

    fund_master_codes = load_codes_from_files(fund_master_paths)
    nav_codes = load_codes_from_files(nav_paths)

    missing_in_nav = fund_master_codes - nav_codes
    extra_in_nav = nav_codes - fund_master_codes

    lines = []
    lines.append(f"Fund master codes: {len(fund_master_codes)}")
    lines.append(f"NAV history codes: {len(nav_codes)}")
    lines.append(f"Codes in fund_master but missing from nav_history: {len(missing_in_nav)}")
    if missing_in_nav:
        lines.append(f"  -> {sorted(missing_in_nav)}")
    lines.append(f"Codes in nav_history but not in fund_master: {len(extra_in_nav)}")
    if extra_in_nav:
        lines.append(f"  -> {sorted(extra_in_nav)}")

    print("\n".join(lines))

    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("# Day 1 - AMFI Code Validation Summary\n\n")
        for line in lines:
            f.write(f"- {line}\n")
    print(f"\nSummary written to {REPORT_PATH}")


if __name__ == "__main__":
    main()
