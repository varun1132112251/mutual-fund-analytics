# Capstone Project I: Mutual Fund Analytics

An end-to-end data analytics and ETL pipeline analyzing Indian mutual fund performance, investor transactions, portfolio holdings, and live NAV trends.

## Team
- **Mahesh Varun** (`@varun1132112251`)
- **Pramodini N**
- **Shashank M B**

## Project Structure
```text
mutual-fund-analytics/
├── data/
│   ├── raw/                 # 10 provided CSV datasets + fetched live NAV CSVs
│   └── processed/           # Cleaned and transformed datasets (Day 2+)
├── notebooks/               # Jupyter notebooks for EDA (Day 2+)
├── sql/                     # SQL schema and analytical queries (Day 2+)
├── dashboard/               # Visualization dashboard files
├── reports/                 # Data quality summary and analytical reports
├── data_ingestion.py        # Loads CSVs, inspects schemas, explores fund_master, validates AMFI codes
├── live_nav_fetch.py        # Fetches live NAV history via mfapi.in for key schemes
├── requirements.txt         # Python dependencies
└── .gitignore
