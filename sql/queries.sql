-- 1. Top 5 funds by AUM
SELECT f.amfi_code, f.scheme_name, a.aum_crore
FROM fact_aum a
JOIN dim_fund f ON a.amfi_code = f.amfi_code
ORDER BY a.aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month
SELECT d.year, d.month, d.month_name, ROUND(AVG(n.nav), 2) AS avg_nav
FROM fact_nav n
JOIN dim_date d ON n.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 3. SIP YoY growth
WITH yearly_sip AS (
    SELECT d.year, SUM(t.amount_inr) AS total_sip
    FROM fact_transactions t
    JOIN dim_date d ON t.date_key = d.date_key
    WHERE t.transaction_type = 'SIP'
    GROUP BY d.year
)
SELECT
    year,
    ROUND(total_sip, 2) AS total_sip,
    ROUND(
        (total_sip - LAG(total_sip) OVER (ORDER BY year)) * 100.0
        / NULLIF(LAG(total_sip) OVER (ORDER BY year), 0),
        2
    ) AS yoy_growth_pct
FROM yearly_sip
ORDER BY year;

-- 4. Transactions count and total amount by state
SELECT state, COUNT(*) AS tx_count, ROUND(SUM(amount_inr), 2) AS total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_amount DESC;

-- 5. Funds with expense_ratio < 1%
SELECT amfi_code, scheme_name, category, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- 6. Transaction breakdown by type
SELECT transaction_type, COUNT(*) AS tx_count, ROUND(SUM(amount_inr), 2) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount DESC;

-- 7. Net inflow (SIP + Lumpsum - Redemption) per fund
SELECT
    f.amfi_code,
    f.scheme_name,
    ROUND(SUM(CASE
        WHEN t.transaction_type IN ('SIP', 'Lumpsum') THEN t.amount_inr
        ELSE -t.amount_inr
    END), 2) AS net_inflow
FROM fact_transactions t
JOIN dim_fund f ON t.amfi_code = f.amfi_code
GROUP BY f.amfi_code, f.scheme_name
ORDER BY net_inflow DESC;

-- 8. Top 5 schemes by 3-year return (excluding anomalies)
SELECT f.amfi_code, f.scheme_name, p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
WHERE p.anomaly_flag = 0 AND p.return_3yr_pct IS NOT NULL
ORDER BY p.return_3yr_pct DESC
LIMIT 5;

-- 9. Investor KYC status distribution
SELECT kyc_status, COUNT(*) AS tx_count, ROUND(SUM(amount_inr), 2) AS total_amount
FROM fact_transactions
GROUP BY kyc_status;

-- 10. Monthly SIP vs Redemption trend
SELECT
    d.year,
    d.month,
    ROUND(SUM(CASE WHEN t.transaction_type = 'SIP' THEN t.amount_inr ELSE 0 END), 2) AS sip_amount,
    ROUND(SUM(CASE WHEN t.transaction_type = 'Redemption' THEN t.amount_inr ELSE 0 END), 2) AS redemption_amount
FROM fact_transactions t
JOIN dim_date d ON t.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;