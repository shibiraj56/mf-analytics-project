"""
Day 6 - Simple Fund Recommender
Given an investor's risk appetite (Low / Moderate / High), recommends the
top 3 funds by Sharpe ratio within the matching risk grade.

Usage:
    python recommender.py
    python recommender.py --risk High
"""

import argparse
import os
import pandas as pd

FUND_MASTER_PATH = os.path.join("data", "raw", "01_fund_master.csv")
PERFORMANCE_PATH = os.path.join("data", "processed", "clean_performance.csv")

RISK_MAP = {
    "Low": ["Low"],
    "Moderate": ["Moderate", "Moderately High"],
    "High": ["High", "Very High"],
}


def recommend_funds(risk_appetite: str, fund_master: pd.DataFrame, performance: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """Return the top_n funds by Sharpe ratio matching the given risk appetite."""
    matching_grades = RISK_MAP.get(risk_appetite, [])
    if not matching_grades:
        raise ValueError(f"Unknown risk appetite '{risk_appetite}'. Choose from: {list(RISK_MAP)}")

    candidates = fund_master[fund_master["risk_category"].isin(matching_grades)]
    merged = candidates.merge(performance[["amfi_code", "sharpe_ratio"]], on="amfi_code")
    return merged.sort_values("sharpe_ratio", ascending=False).head(top_n)[
        ["amfi_code", "scheme_name", "risk_category", "sharpe_ratio"]
    ]


def main():
    parser = argparse.ArgumentParser(description="Recommend mutual funds by risk appetite.")
    parser.add_argument("--risk", choices=list(RISK_MAP), default=None,
                         help="Investor risk appetite. If omitted, prints recommendations for all three.")
    args = parser.parse_args()

    if not os.path.exists(FUND_MASTER_PATH) or not os.path.exists(PERFORMANCE_PATH):
        print("Missing input files. Make sure you've run data_cleaning.py and have "
              f"'{FUND_MASTER_PATH}' available.")
        return

    fund_master = pd.read_csv(FUND_MASTER_PATH)
    performance = pd.read_csv(PERFORMANCE_PATH)

    appetites = [args.risk] if args.risk else list(RISK_MAP)

    for appetite in appetites:
        print(f"\nTop picks for '{appetite}' risk appetite:")
        table = recommend_funds(appetite, fund_master, performance)
        if table.empty:
            print("  No matching funds found.")
        else:
            print(table.to_string(index=False))


if __name__ == "__main__":
    main()
