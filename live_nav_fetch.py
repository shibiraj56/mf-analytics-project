"""
Day 1 - Live NAV Fetch
Fetches live/historical NAV data from mfapi.in for:
  - HDFC Top 100 Direct        (125497)
  - SBI Bluechip                (119551)
  - ICICI Bluechip              (120503)
  - Nippon Large Cap            (118632)
  - Axis Bluechip                (119092)
  - Kotak Bluechip                (120841)

Parses each JSON response and saves it as a raw CSV in data/raw/.

Usage:
    python live_nav_fetch.py
"""

import os
import time
import requests
import pandas as pd

API_BASE = "https://api.mfapi.in/mf/{scheme_code}"
RAW_DATA_DIR = os.path.join("data", "raw")

SCHEMES = {
    "125497": "HDFC_Top_100_Direct",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip",
}


def fetch_scheme_nav(scheme_code: str) -> dict:
    """GET the NAV history for a single scheme code from mfapi.in."""
    url = API_BASE.format(scheme_code=scheme_code)
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()


def save_scheme_csv(scheme_code: str, label: str, payload: dict, out_dir: str) -> str:
    """Convert the mfapi.in JSON payload into a CSV: nav_history + a bit of fund meta."""
    meta = payload.get("meta", {})
    nav_data = payload.get("data", [])

    df = pd.DataFrame(nav_data)  # columns: date, nav
    if not df.empty:
        df["scheme_code"] = scheme_code
        df["scheme_name"] = meta.get("scheme_name", label)
        df["fund_house"] = meta.get("fund_house")
        df["scheme_category"] = meta.get("scheme_category")
        df["scheme_type"] = meta.get("scheme_type")

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"nav_{scheme_code}_{label}.csv")
    df.to_csv(out_path, index=False)
    return out_path


def main():
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    results = []

    for scheme_code, label in SCHEMES.items():
        try:
            print(f"Fetching NAV for {label} ({scheme_code})...")
            payload = fetch_scheme_nav(scheme_code)
            out_path = save_scheme_csv(scheme_code, label, payload, RAW_DATA_DIR)
            rows = len(payload.get("data", []))
            print(f"  -> saved {rows} NAV records to {out_path}")
            results.append((scheme_code, label, rows, out_path))
        except Exception as e:
            print(f"  -> FAILED for {label} ({scheme_code}): {e}")
            results.append((scheme_code, label, 0, None))
        time.sleep(0.5)  # be polite to the API

    print("\nSummary:")
    for scheme_code, label, rows, out_path in results:
        status = f"{rows} records -> {out_path}" if out_path else "FAILED"
        print(f"  {scheme_code} ({label}): {status}")


if __name__ == "__main__":
    main()
