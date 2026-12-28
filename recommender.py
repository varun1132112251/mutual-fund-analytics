import sqlite3
import pandas as pd

DB_PATH = "bluestock_mf.db"


def recommend_funds(risk_appetite: str, top_n: int = 3, db_path: str = DB_PATH) -> pd.DataFrame:
    risk_clean = risk_appetite.strip().lower()
    if risk_clean not in {"low", "moderate", "high"}:
        raise ValueError("Risk appetite must be one of: Low, Moderate, High")

    conn = sqlite3.connect(db_path)
    df = pd.read_sql(
        """
        SELECT amfi_code, scheme_name, fund_house, category, risk_grade,
               sharpe_ratio, return_1yr_pct, return_3yr_pct, std_dev_ann_pct, aum_crore
        FROM fact_performance
        WHERE sharpe_ratio IS NOT NULL
        """,
        conn
    )
    conn.close()

    filtered = df[df['risk_grade'].str.strip().str.lower().str.contains(risk_clean, na=False)]
    if filtered.empty:
        print(f"No funds found matching risk_grade: {risk_appetite}")
        return pd.DataFrame()

    recs = filtered.sort_values('sharpe_ratio', ascending=False).head(top_n).reset_index(drop=True)
    return recs


if __name__ == "__main__":
    user_risk = input("Enter your risk appetite (Low / Moderate / High): ")
    result = recommend_funds(user_risk, top_n=3)
    if not result.empty:
        print(f"\nTop 3 Recommended Funds for '{user_risk.strip().capitalize()}' Risk (by Sharpe Ratio):")
        print(result.to_string(index=False))