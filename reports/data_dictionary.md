# Mutual Fund Analytics — Data Dictionary

## Dimension Tables

### `dim_fund`
| Column | Type | Definition | Source |
|---|---|---|---|
| `amfi_code` | TEXT (PK) | Unique AMFI scheme code | `scheme_performance.csv` |
| `scheme_name` | TEXT | Official mutual fund scheme name | `scheme_performance.csv` |
| `fund_house` | TEXT | Asset Management Company (AMC) name | `scheme_performance.csv` |
| `category` | TEXT | Fund category (Equity, Debt, Hybrid, etc.) | `scheme_performance.csv` |
| `plan` | TEXT | Plan type (Direct / Regular) | `scheme_performance.csv` |
| `expense_ratio_pct` | REAL | Annual fee percentage (validated 0.1%–2.5%) | `scheme_performance.csv` |
| `morningstar_rating` | REAL | Scheme Morningstar star rating | `scheme_performance.csv` |
| `risk_grade` | TEXT | Risk classification label | `scheme_performance.csv` |

### `dim_date`
| Column | Type | Definition | Source |
|---|---|---|---|
| `date_key` | TEXT (PK) | Calendar date (`YYYY-MM-DD`) | Derived |
| `year` | INTEGER | 4-digit calendar year | Derived |
| `quarter` | INTEGER | Quarter number (1–4) | Derived |
| `month` | INTEGER | Month number (1–12) | Derived |
| `month_name` | TEXT | Full month name | Derived |
| `day` | INTEGER | Day of month (1–31) | Derived |
| `is_weekend` | INTEGER | 1 if Saturday/Sunday, else 0 | Derived |

## Fact Tables

### `fact_nav`
| Column | Type | Definition | Source |
|---|---|---|---|
| `nav_id` | INTEGER (PK) | Surrogate primary key | Auto-increment |
| `amfi_code` | TEXT (FK) | References `dim_fund.amfi_code` | `nav_history.csv` |
| `date_key` | TEXT (FK) | References `dim_date.date_key` | `nav_history.csv` |
| `nav` | REAL | Net Asset Value (> 0, forward-filled for holidays/weekends) | `nav_history.csv` |

### `fact_transactions`
| Column | Type | Definition | Source |
|---|---|---|---|
| `transaction_id` | INTEGER (PK) | Surrogate primary key | Auto-increment |
| `investor_id` | TEXT | Unique investor identifier | `investor_transactions.csv` |
| `amfi_code` | TEXT (FK) | References `dim_fund.amfi_code` | `investor_transactions.csv` |
| `date_key` | TEXT (FK) | Transaction date (references `dim_date.date_key`) | `investor_transactions.csv` |
| `transaction_type` | TEXT | Standardized value: `SIP`, `Lumpsum`, or `Redemption` | `investor_transactions.csv` |
| `amount_inr` | REAL | Transaction amount in INR (> 0) | `investor_transactions.csv` |
| `state` | TEXT | Investor state | `investor_transactions.csv` |
| `city` | TEXT | Investor city | `investor_transactions.csv` |
| `city_tier` | TEXT | City tier classification (e.g., Tier 1, Tier 2) | `investor_transactions.csv` |
| `age_group` | TEXT | Investor age bracket | `investor_transactions.csv` |
| `gender` | TEXT | Investor gender | `investor_transactions.csv` |
| `annual_income_lakh` | REAL | Investor annual income in INR Lakhs | `investor_transactions.csv` |
| `payment_mode` | TEXT | Payment method used for the transaction | `investor_transactions.csv` |
| `kyc_status` | TEXT | KYC enum: `Verified`, `Pending`, or `Rejected` | `investor_transactions.csv` |

### `fact_performance`
| Column | Type | Definition | Source |
|---|---|---|---|
| `perf_id` | INTEGER (PK) | Surrogate primary key | Auto-increment |
| `amfi_code` | TEXT (FK) | References `dim_fund.amfi_code` | `scheme_performance.csv` |
| `scheme_name` | TEXT | Official mutual fund scheme name | `scheme_performance.csv` |
| `fund_house` | TEXT | Asset Management Company (AMC) name | `scheme_performance.csv` |
| `category` | TEXT | Fund category | `scheme_performance.csv` |
| `plan` | TEXT | Plan type (Direct / Regular) | `scheme_performance.csv` |
| `return_1yr_pct` | REAL | 1-year trailing return (%) | `scheme_performance.csv` |
| `return_3yr_pct` | REAL | 3-year annualized return (%) | `scheme_performance.csv` |
| `return_5yr_pct` | REAL | 5-year annualized return (%) | `scheme_performance.csv` |
| `benchmark_3yr_pct` | REAL | 3-year benchmark return (%) | `scheme_performance.csv` |
| `alpha` | REAL | Excess return relative to benchmark | `scheme_performance.csv` |
| `beta` | REAL | Sensitivity/volatility relative to benchmark | `scheme_performance.csv` |
| `sharpe_ratio` | REAL | Risk-adjusted return ratio | `scheme_performance.csv` |
| `sortino_ratio` | REAL | Downside risk-adjusted return ratio | `scheme_performance.csv` |
| `std_dev_ann_pct` | REAL | Annualized standard deviation (%) | `scheme_performance.csv` |
| `max_drawdown_pct` | REAL | Maximum peak-to-trough decline (%) | `scheme_performance.csv` |
| `aum_crore` | REAL | Assets Under Management in INR Crores | `scheme_performance.csv` |
| `expense_ratio_pct` | REAL | Annual fee percentage (validated 0.1%–2.5%) | `scheme_performance.csv` |
| `morningstar_rating` | REAL | Scheme Morningstar star rating | `scheme_performance.csv` |
| `risk_grade` | TEXT | Risk classification label | `scheme_performance.csv` |
| `anomaly_flag` | INTEGER | 1 if missing/outlier return (|r| > 100%) or invalid expense ratio, else 0 | Derived |

### `fact_aum`
| Column | Type | Definition | Source |
|---|---|---|---|
| `aum_id` | INTEGER (PK) | Surrogate primary key | Auto-increment |
| `amfi_code` | TEXT (FK) | References `dim_fund.amfi_code` | `scheme_performance.csv` |
| `aum_crore` | REAL | Assets Under Management in INR Crores (>= 0) | `scheme_performance.csv` |