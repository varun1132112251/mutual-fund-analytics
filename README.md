# Mutual Fund Analytics — Capstone Project I

An end-to-end data analytics and business intelligence project analyzing Indian mutual fund performance, investor behavior, SIP inflows, and market trends across 10 AMCs and 40 schemes (2022–2026).

---

## Project Overview

This capstone project implements a complete analytics workflow:
- **Automated ETL Pipeline:** Ingests, validates, cleans, and loads 16 raw CSV datasets into a normalized SQLite star-schema database (`bluestock_mf.db`).
- **Exploratory Data Analysis (EDA):** Examines AUM growth, investor demographics, transaction patterns, and category inflows.
- **Performance & Risk Analytics:** Computes annualized returns, Alpha, Beta, Sharpe Ratio, Sortino Ratio, rolling volatility, and VaR/CVaR metrics.
- **Interactive Power BI Dashboard:** A 4-page executive report with a hidden drill-through NAV detail page, custom Bluestock theme, and interactive slicers.
- **Fund Recommender:** Command-line tool (`recommender.py`) for filtering schemes by risk profile and performance criteria.

---

## Project Structure

```text
mutual-fund-analytics/
├── dashboard/
│   ├── bluestock_mf_dashboard.pbix     # Power BI interactive dashboard
│   ├── bluestock_theme.json            # Custom Power BI theme
│   ├── dashboard.pdf                   # Exported PDF snapshot (4 pages)
│   ├── 01_industry_overview.png
│   ├── 02_fund_performance.png
│   ├── 03_investor_analytics.png
│   └── 04_sip_market_trends.png
├── data/
│   ├── raw/                            # Source CSV files (16 datasets)
│   └── processed/                      # Cleaned & transformed CSV outputs
├── notebooks/
│   ├── EDA_Analysis.ipynb
│   ├── Performance_Analytics.ipynb
│   └── Advanced_Analytics.ipynb
├── reports/
│   ├── eda_charts/                     # Exported EDA visualizations
│   ├── alpha_beta.csv
│   ├── benchmark_comparison.png
│   ├── data_dictionary.md
│   ├── data_quality_summary.md
│   ├── fund_scorecard.csv
│   ├── rolling_sharpe_chart.png
│   └── var_cvar_report.csv
├── sql/
│   └── schema.sql                      # SQLite star-schema definition
├── clean_and_load.py                   # Cleans CSVs and loads SQLite DB
├── data_ingestion.py                   # Inspects raw CSVs & validates AMFI codes
├── live_nav_fetch.py                   # Optional live NAV fetcher (api.mfapi.in)
├── recommender.py                      # CLI mutual fund recommender
├── run_pipeline.py                     # Master ETL execution script
├── requirements.txt
└── README.md
```

---

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone [https://github.com/varun1132112251/mutual-fund-analytics.git](https://github.com/varun1132112251/mutual-fund-analytics.git)
   cd mutual-fund-analytics
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run the ETL Pipeline

Execute the master pipeline script from the project root:

```bash
python run_pipeline.py
```

This script runs:
1. **`data_ingestion.py`** — Loads all 16 CSVs from `data/raw/`, inspects shapes/types/missing values, and validates AMFI codes between `fund_master.csv` and `nav_history.csv`.
2. **`clean_and_load.py`** — Cleans `nav_history`, `investor_transactions`, and `scheme_performance`, builds `dim_date`, exports processed CSVs to `data/processed/`, creates `bluestock_mf.db` from `sql/schema.sql`, and verifies CSV-to-DB row counts.

*(Optional)* To fetch updated historical NAVs directly from the AMFI API (`api.mfapi.in`):
```bash
python live_nav_fetch.py
```

---

## How to Open the Dashboard

1. Install [Power BI Desktop](https://powerbi.microsoft.com/desktop/) (Windows).
2. Open **`dashboard/bluestock_mf_dashboard.pbix`**.
3. If prompted for data source paths, point to the CSV files inside `data/processed/` (or `bluestock_mf.db` in the root folder) and click **Refresh**.
4. Navigate across the 4 main pages:
   - **Industry Overview** — KPI cards (AUM, SIP inflows, folios, schemes), AUM trend, and AMC breakdown.
   - **Fund Performance** — Return vs. volatility scatter plot, NAV vs. benchmark comparison, and sortable scorecard.
   - **Investor Analytics** — Geographic distribution, transaction type mix, age-group SIP averages, and volume trends.
   - **SIP & Market Trends** — Dual-axis SIP vs. NIFTY 50 chart, top category inflows, and monthly inflow heatmap.
   - **NAV Detail *(Hidden Drill-Through)*** — Right-click any fund on *Fund Performance* to drill through to its historical NAV chart.

*(A static PDF export is also available at `dashboard/dashboard.pdf` along with PNG screenshots of each page.)*

---

## Dataset Descriptions

| Dataset | Rows | Description |
| :--- | :---: | :--- |
| `fund_master.csv` | 40 | Scheme metadata (AMFI code, AMC, category, sub-category, expense ratio, benchmark, SEBI code). |
| `nav_history.csv` | 46,000 | Daily historical Net Asset Values (NAV) across 40 schemes. |
| `investor_transactions.csv` | 32,778 | Anonymized investor transactions (SIP, Lumpsum, Redemption), demographics, and KYC status. |
| `scheme_performance.csv` | 40 | Pre-computed 1Y/3Y/5Y returns, Alpha, Beta, Sharpe, Sortino, drawdown, AUM, and Morningstar ratings. |
| `aum_by_fund_house.csv` | 90 | Quarterly/period AUM (₹ lakh crore & crore) and scheme counts by AMC. |
| `benchmark_indices.csv` | 8,050 | Daily closing values for market benchmarks (e.g., NIFTY 50). |
| `category_inflows.csv` | 144 | Monthly net inflows (₹ crore) by mutual fund category. |
| `industry_folio_count.csv` | 21 | Industry-wide folio counts (crore) split by equity, debt, hybrid, and others. |
| `monthly_sip_inflows.csv` | 48 | Monthly SIP inflows, active/new SIP accounts, SIP AUM, and YoY growth. |
| `portfolio_holdings.csv` | 322 | Underlying stock holdings, sectors, weights, and market values per scheme. |
| `live_nav_*.csv` | ~3,200–3,700 each | Live historical NAV extracts for 6 flagship schemes fetched via `api.mfapi.in`. |

> **Note:** SQLite database files (`*.db`) and virtual environments (`.venv/`, `venv/`) are excluded from version control via `.gitignore`. Run `python run_pipeline.py` to regenerate `bluestock_mf.db` locally.

---

## License & Acknowledgments

Developed as part of the **Bluestock Fintech — Capstone Project I (Mutual Fund Analytics)**.