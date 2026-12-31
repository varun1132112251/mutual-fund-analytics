"""Clean raw mutual fund datasets and load them into the SQLite star schema."""
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = "bluestock_mf.db"


def clean_nav_history() -> pd.DataFrame:
    """Clean raw NAV history, forward-fill missing values, and export CSV."""
    df = pd.read_csv(RAW_DIR / "nav_history.csv")
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.dropna(subset=["amfi_code", "date"])
    df = df.sort_values(["amfi_code", "date"]).drop_duplicates(subset=["amfi_code", "date"], keep="last")
    df["nav"] = df.groupby("amfi_code")["nav"].ffill()
    df = df[df["nav"] > 0].copy()
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    df.to_csv(PROCESSED_DIR / "nav_history_cleaned.csv", index=False)
    return df


def clean_investor_transactions() -> pd.DataFrame:
    """Standardize transaction types and KYC statuses, filter invalid rows, and export CSV."""
    df = pd.read_csv(RAW_DIR / "investor_transactions.csv")
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")

    tx_map = {
        "sip": "SIP",
        "systematic investment plan": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "purchase": "Lumpsum",
        "redemption": "Redemption",
        "redeem": "Redemption",
    }
    df["transaction_type"] = (
        df["transaction_type"].astype(str).str.strip().str.lower().map(tx_map)
    )

    kyc_valid = {"Verified", "Pending", "Rejected"}
    df["kyc_status"] = df["kyc_status"].astype(str).str.strip().str.title()
    df = df[
        df["transaction_date"].notna()
        & (df["amount_inr"] > 0)
        & df["transaction_type"].isin(["SIP", "Lumpsum", "Redemption"])
        & df["kyc_status"].isin(kyc_valid)
    ].copy()

    df["transaction_date"] = df["transaction_date"].dt.strftime("%Y-%m-%d")
    df = df.drop_duplicates()
    df.to_csv(PROCESSED_DIR / "investor_transactions_cleaned.csv", index=False)
    return df


def clean_scheme_performance() -> pd.DataFrame:
    """Validate returns and expense ratios, flag anomalies, and export processed CSV."""
    df = pd.read_csv(RAW_DIR / "scheme_performance.csv")
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()
    return_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct"]
    for col in return_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["expense_ratio_pct"] = pd.to_numeric(df["expense_ratio_pct"], errors="coerce")
    df["aum_crore"] = pd.to_numeric(df["aum_crore"], errors="coerce")
    df["anomaly_flag"] = (
        df[return_cols].abs().gt(100).any(axis=1)
        | df[return_cols].isna().any(axis=1)
        | ~df["expense_ratio_pct"].between(0.1, 2.5)
    ).astype(int)

    df = df[df["expense_ratio_pct"].between(0.1, 2.5)].copy()
    df = df.drop_duplicates(subset=["amfi_code"], keep="last")
    df.to_csv(PROCESSED_DIR / "scheme_performance_cleaned.csv", index=False)
    return df


def build_dim_date(*date_series: pd.Series) -> pd.DataFrame:
    """Build and export the date dimension table from provided date columns."""
    combined = pd.concat([pd.to_datetime(s, errors="coerce") for s in date_series]).dropna().unique()
    d = pd.DataFrame({"dt": pd.to_datetime(combined)}).sort_values("dt")
    d["date_key"] = d["dt"].dt.strftime("%Y-%m-%d")
    d["year"] = d["dt"].dt.year
    d["quarter"] = d["dt"].dt.quarter
    d["month"] = d["dt"].dt.month
    d["month_name"] = d["dt"].dt.strftime("%B")
    d["day"] = d["dt"].dt.day
    d["is_weekend"] = (d["dt"].dt.dayofweek >= 5).astype(int)
    dim_date = d[["date_key", "year", "quarter", "month", "month_name", "day", "is_weekend"]]
    dim_date.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)
    return dim_date


def load_to_sqlite() -> None:
    """Create the SQLite database from schema.sql, load all tables, and verify row counts."""
    nav_df = clean_nav_history()
    tx_df = clean_investor_transactions()
    perf_df = clean_scheme_performance()
    dim_date = build_dim_date(nav_df["date"], tx_df["transaction_date"])

    dim_fund = perf_df[
        ["amfi_code", "scheme_name", "fund_house", "category", "plan", "expense_ratio_pct", "morningstar_rating", "risk_grade"]
    ].drop_duplicates(subset=["amfi_code"])
    fact_aum = perf_df[["amfi_code", "aum_crore"]].dropna(subset=["aum_crore"])

    db_file = Path(DB_PATH)
    if db_file.exists():
        db_file.unlink()

    engine = create_engine(f"sqlite:///{DB_PATH}")
    schema_sql = Path("sql/schema.sql").read_text(encoding="utf-8")

    with engine.begin() as conn:
        for stmt in schema_sql.split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(text(stmt))

    tables = {
        "dim_fund": dim_fund,
        "dim_date": dim_date,
        "fact_nav": nav_df.rename(columns={"date": "date_key"})[["amfi_code", "date_key", "nav"]],
        "fact_transactions": tx_df.rename(columns={"transaction_date": "date_key"}),
        "fact_performance": perf_df,
        "fact_aum": fact_aum,
    }

    for table_name, frame in tables.items():
        frame.to_sql(table_name, con=engine, if_exists="append", index=False)

    with engine.connect() as conn:
        for table_name, frame in tables.items():
            db_count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
            print(f"{table_name}: csv={len(frame)} | db={db_count} | match={len(frame) == db_count}")


if __name__ == "__main__":
    load_to_sqlite()