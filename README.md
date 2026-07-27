# Mutual Fund Analytics — Day 1: Project Setup + Data Ingestion (ETL)

## Folder structure
```
data/raw/          # raw input CSVs + fetched NAV data land here
data/processed/     # cleaned/processed data goes here (Day 2+)
notebooks/          # exploratory Jupyter notebooks
sql/                 # SQL scripts/queries
dashboard/           # dashboard code (Day 2+)
reports/             # generated summaries (data quality, AMFI validation, etc.)
```

## Setup
```bash
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Steps to complete Day 1

1. **Add your 10 provided CSV datasets** to `data/raw/`.
2. **Run data ingestion & inspection:**
   ```bash
   python data_ingestion.py
   ```
   Prints `.shape`, `.dtypes`, `.head()` for every CSV in `data/raw/` and writes
   `reports/day1_data_quality_summary.md`.
3. **Fetch live NAV data:**
   ```bash
   python live_nav_fetch.py
   ```
   Pulls NAV history for HDFC Top 100 Direct (125497) and the 5 key schemes
   (SBI Bluechip, ICICI Bluechip, Nippon Large Cap, Axis Bluechip, Kotak
   Bluechip) from mfapi.in and saves each as a CSV in `data/raw/`.
4. **Explore the fund master file:**
   ```bash
   python explore_fund_master.py
   ```
   Prints unique fund houses, categories, sub-categories, risk grades, and
   notes on AMFI scheme code structure. If your fund master file has
   different column names, edit `CANDIDATE_COLUMNS` at the top of the script.
5. **Validate AMFI codes:**
   ```bash
   python validate_amfi_codes.py
   ```
   Confirms every code in fund_master exists in nav_history and writes
   `reports/day1_amfi_validation_summary.md`.
6. **Commit and push:**
   ```bash
   git add .
   git commit -m "Day 1: Data ingestion complete"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

## Deliverables checklist
- [x] `data_ingestion.py`
- [x] `live_nav_fetch.py`
- [x] `requirements.txt`
- [ ] GitHub repo with Day 1 commit (run the commands in step 6 above)
