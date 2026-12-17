# Day 1: Data Quality & Ingestion Summary

## 1. Datasets Loaded (10 Provided CSVs)
All 10 raw CSV datasets were successfully ingested from `data/raw/`:
- **01_fund_master.csv**: 40 rows, 15 columns (0 missing values)
- **02_nav_history.csv**: 46,000 rows, 3 columns (0 missing values)
- **03_aum_by_fund_house.csv**: 90 rows, 5 columns (0 missing values)
- **04_monthly_sip_inflows.csv**: 48 rows, 6 columns (**12 missing values** in `yoy_growth_pct`)
- **05_category_inflows.csv**: 144 rows, 3 columns (0 missing values)
- **06_industry_folio_count.csv**: 21 rows, 6 columns (0 missing values)
- **07_scheme_performance.csv**: 40 rows, 19 columns (0 missing values)
- **08_investor_transactions.csv**: 32,778 rows, 13 columns (0 missing values)
- **09_portfolio_holdings.csv**: 322 rows, 8 columns (0 missing values)
- **10_benchmark_indices.csv**: 8,050 rows, 3 columns (0 missing values)

## 2. Anomalies & Observations
- **Missing Values:** Only `monthly_sip_inflows.csv` has missing values—12 `NaN` entries in `yoy_growth_pct`. These correspond to the first 12 months (`2022-01` to `2022-12`), which is expected because Year-over-Year growth cannot be calculated without the prior year's baseline data.
- **Data Types:** All date/month columns (`date`, `transaction_date`, `portfolio_date`, `launch_date`, `month`) are currently stored as strings (`str`/`object`) and should be converted to `datetime` during the data cleaning/transformation phase.
- **Sub-Category Naming:** In `fund_master.csv`, both `Index` and `Index/ETF` exist as separate `sub_category` values—worth checking if they should be standardized or kept distinct.

## 3. AMFI Scheme Code Validation
- Unique `amfi_code` count in `fund_master.csv`: **40**
- Unique `amfi_code` count in `nav_history.csv`: **40**
- Codes in `fund_master` missing from `nav_history`: **0**
- Extra codes in `nav_history` not in `fund_master`: **0**
- **Result:** 100% referential integrity confirmed between `fund_master` and `nav_history`.

## 4. Live NAV Data Fetched (`mfapi.in`)
- HDFC Top 100 Direct (`125497`): 3,228 rows saved
- SBI Bluechip (`119551`): 3,371 rows saved
- ICICI Bluechip (`120503`): 3,443 rows saved
- Nippon Large Cap (`118632`): 3,434 rows saved
- Axis Bluechip (`119092`): 3,700 rows saved
- Kotak Bluechip (`120841`): 3,437 rows saved