"""
Master Pipeline Runner - Bluestock MF Capstone
Runs the full ETL + analytics pipeline end to end, in order:

  1. data_ingestion.py    - load & inspect the 10 raw CSVs
  2. live_nav_fetch.py    - fetch live NAV from mfapi.in
  3. explore_fund_master.py - fund master exploration
  4. validate_amfi_codes.py - cross-check AMFI codes
  5. data_cleaning.py     - clean nav/transactions/performance
  6. load_to_sqlite.py    - build bluestock_mf.db
  7. run_queries.py       - run the 10 analytical SQL queries

Notebooks (EDA_Analysis.ipynb, Performance_Analytics.ipynb,
Advanced_Analytics.ipynb) are run separately in Jupyter/VS Code, since they
involve manual review of charts and findings rather than one-shot execution.

Usage:
    python run_pipeline.py
    python run_pipeline.py --skip-fetch   # skip the live mfapi.in fetch step
"""

import argparse
import subprocess
import sys
import time

PIPELINE_STEPS = [
    ("data_ingestion.py", "Loading and inspecting raw datasets"),
    ("live_nav_fetch.py", "Fetching live NAV data from mfapi.in"),
    ("explore_fund_master.py", "Exploring fund master data"),
    ("validate_amfi_codes.py", "Validating AMFI codes"),
    ("data_cleaning.py", "Cleaning NAV, transactions, and performance data"),
    ("load_to_sqlite.py", "Loading cleaned data into SQLite"),
    ("run_queries.py", "Running analytical SQL queries"),
]


def run_step(script_name: str, description: str) -> bool:
    print("=" * 80)
    print(f"STEP: {description}")
    print(f"Running {script_name}...")
    print("=" * 80)

    start = time.time()
    result = subprocess.run([sys.executable, script_name], capture_output=False)
    elapsed = time.time() - start

    if result.returncode != 0:
        print(f"\n[FAILED] {script_name} exited with code {result.returncode} after {elapsed:.1f}s")
        return False

    print(f"\n[OK] {script_name} completed in {elapsed:.1f}s\n")
    return True


def main():
    parser = argparse.ArgumentParser(description="Run the full Bluestock MF Capstone pipeline.")
    parser.add_argument("--skip-fetch", action="store_true",
                         help="Skip live_nav_fetch.py (useful if mfapi.in is slow/unavailable).")
    args = parser.parse_args()

    steps = PIPELINE_STEPS
    if args.skip_fetch:
        steps = [s for s in steps if s[0] != "live_nav_fetch.py"]
        print("Skipping live_nav_fetch.py (--skip-fetch passed)\n")

    for script_name, description in steps:
        success = run_step(script_name, description)
        if not success:
            print(f"\nPipeline stopped at '{script_name}'. Fix the error above and re-run.")
            sys.exit(1)

    print("=" * 80)
    print("PIPELINE COMPLETE")
    print("=" * 80)
    print("All ETL and analytics steps finished successfully.")
    print("Next: open the notebooks in notebooks/ to run EDA, performance, and")
    print("advanced analytics, then open the Power BI dashboard.")


if __name__ == "__main__":
    main()
