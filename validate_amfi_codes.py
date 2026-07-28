"""
Day 1 - Validate AMFI Codes
Confirms every amfi_code in 01_fund_master.csv exists in 02_nav_history.csv,
and writes a short data quality summary.

Usage:
    python validate_amfi_codes.py
"""

import os
import pandas as pd

RAW_DATA_DIR = os.path.join("data", "raw")
FUND_MASTER_PATH = os.path.join(RAW_DATA_DIR, "01_fund_master.csv")
NAV_HISTORY_PATH = os.path.join(RAW_DATA_DIR, "02_nav_history.csv")
REPORT_PATH = os.path.join("reports", "day1_amfi_validation_summary.md")


def main():
    if not os.path.exists(FUND_MASTER_PATH):
        print(f"'{FUND_MASTER_PATH}' not found.")
        return
    if not os.path.exists(NAV_HISTORY_PATH):
        print(f"'{NAV_HISTORY_PATH}' not found.")
        return

    fund_master = pd.read_csv(FUND_MASTER_PATH)
    nav_history = pd.read_csv(NAV_HISTORY_PATH)

    fm_codes = set(fund_master["amfi_code"].dropna().astype(str))
    nav_codes = set(nav_history["amfi_code"].dropna().astype(str))

    missing_in_nav = fm_codes - nav_codes
    extra_in_nav = nav_codes - fm_codes

    lines = [
        f"Fund master codes: {len(fm_codes)}",
        f"NAV history codes: {len(nav_codes)}",
        f"Codes in fund_master but missing from nav_history: {len(missing_in_nav)}",
    ]
    if missing_in_nav:
        lines.append(f"  -> {sorted(missing_in_nav)}")
    lines.append(f"Codes in nav_history but not in fund_master: {len(extra_in_nav)}")
    if extra_in_nav:
        lines.append(f"  -> {sorted(extra_in_nav)}")

    # per-scheme NAV row counts, useful sanity check against the ~46,000 total rows expected
    counts = nav_history.groupby("amfi_code").size().sort_values(ascending=False)
    lines.append(f"NAV rows per scheme - min: {counts.min()}, max: {counts.max()}, mean: {counts.mean():.1f}")

    print("\n".join(lines))

    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("# Day 1 - AMFI Code Validation Summary\n\n")
        for line in lines:
            f.write(f"- {line}\n")
    print(f"\nSummary written to {REPORT_PATH}")


if __name__ == "__main__":
    main()
