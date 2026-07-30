# Day 2 - Data Cleaning Log

- nav_history: removed 0 duplicate (amfi_code, date) row(s)
- nav_history: final shape (46000, 4)
- investor_transactions: dropped 0 row(s) with amount_inr <= 0
- investor_transactions: final shape (32778, 13)
- scheme_performance: final shape (40, 19)
- 
All cleaned files written to data/processed/
