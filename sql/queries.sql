-- Day 2 - Analytical SQL Queries
-- Bluestock MF Capstone (run against data/db/bluestock_mf.db)

-- 1. Top 5 funds by AUM (from fact_performance, which carries aum_crore per fund)
SELECT f.scheme_name, f.fund_house, p.aum_crore
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month, per scheme
SELECT amfi_code, strftime('%Y-%m', date) AS month, ROUND(AVG(nav), 4) AS avg_nav
FROM fact_nav
GROUP BY amfi_code, month
ORDER BY amfi_code, month;

-- 3. SIP inflow YoY growth (already computed, just pull it)
SELECT month, sip_inflow_crore, yoy_growth_pct
FROM fact_sip_industry
ORDER BY month;

-- 4. Total transaction amount by state
SELECT state, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- 5. Funds with expense_ratio_pct < 1%
SELECT scheme_name, fund_house, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- 6. Fund category breakdown - count of funds and avg expense ratio per category
SELECT category, sub_category, COUNT(*) AS fund_count, ROUND(AVG(expense_ratio_pct), 2) AS avg_expense_ratio
FROM dim_fund
GROUP BY category, sub_category
ORDER BY category, fund_count DESC;

-- 7. Top 5 funds by Sharpe ratio (risk-adjusted return)
SELECT f.scheme_name, f.fund_house, p.sharpe_ratio, p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.sharpe_ratio DESC
LIMIT 5;

-- 8. Transaction type split (SIP vs Lumpsum vs Redemption) with total amount
SELECT transaction_type, COUNT(*) AS tx_count, SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;

-- 9. AUM growth by fund house over time (latest vs earliest snapshot)
SELECT fund_house,
       MIN(date) AS earliest_date,
       MAX(date) AS latest_date,
       MIN(aum_crore) AS earliest_aum,
       MAX(aum_crore) AS latest_aum
FROM fact_aum
GROUP BY fund_house
ORDER BY latest_aum DESC;

-- 10. Investor age group vs average SIP transaction amount
SELECT age_group, transaction_type, COUNT(*) AS tx_count, ROUND(AVG(amount_inr), 2) AS avg_amount_inr
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY age_group
ORDER BY avg_amount_inr DESC;
