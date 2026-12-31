"""Inspect raw CSV datasets and validate AMFI scheme codes across files."""
import os
import glob
import pandas as pd

RAW_DATA_DIR = "data/raw"

def load_and_inspect_csvs():
    """Load all CSV files from data/raw and print shape, types, samples, and missing counts."""
    csv_files = glob.glob(os.path.join(RAW_DATA_DIR, "*.csv"))
    dataframes = {}

    print(f"Found {len(csv_files)} CSV files in {RAW_DATA_DIR}\n" + "="*50)

    for file_path in sorted(csv_files):
        file_name = os.path.basename(file_path)
        key_name = os.path.splitext(file_name)[0]
        
        try:
            df = pd.read_csv(file_path)
            dataframes[key_name] = df
            
            print(f"\nDataset: {file_name}")
            print(f"Shape: {df.shape}")
            print("\nData Types:")
            print(df.dtypes)
            print("\nFirst 5 Rows:")
            print(df.head())
            
            # Quick anomaly check: missing values
            nulls = df.isnull().sum()
            if nulls.sum() > 0:
                print("\nMissing Values:")
                print(nulls[nulls > 0])
            else:
                print("\nMissing Values: None")
                
            print("-" * 50)
        except Exception as e:
            print(f"Error loading {file_name}: {e}")
            
    return dataframes

def explore_fund_master(df):
    """Display unique values for key categorical columns in the fund master dataset."""
    print("\n" + "="*50)
    print("EXPLORING FUND MASTER")
    print("="*50)
    
    # Update these column names if they differ slightly in your actual CSV
    possible_cols = ['fund_house', 'amc_name', 'category', 'sub_category', 'risk_grade', 'risk_level']
    
    for col in df.columns:
        if any(k in col.lower() for k in ['house', 'amc', 'category', 'risk']):
            print(f"\nUnique values in '{col}' ({df[col].nunique()} total):")
            print(df[col].dropna().unique()[:20])  # Show up to 20

def validate_amfi_codes(fund_master, nav_history):
    """Check for missing or extra AMFI scheme codes between fund_master and nav_history."""
    print("\n" + "="*50)
    print("VALIDATING AMFI SCHEME CODES")
    print("="*50)
    
    # Adjust 'scheme_code' below if your CSV uses a different column name (e.g., 'amfi_code')
    fm_col = next((c for c in fund_master.columns if 'code' in c.lower()), None)
    nh_col = next((c for c in nav_history.columns if 'code' in c.lower()), None)
    
    if not fm_col or not nh_col:
        print(f"Could not auto-detect scheme code columns. Found: {fund_master.columns.tolist()} | {nav_history.columns.tolist()}")
        return

    fm_codes = set(fund_master[fm_col].dropna().astype(str).unique())
    nh_codes = set(nav_history[nh_col].dropna().astype(str).unique())
    
    missing_in_nav = fm_codes - nh_codes
    extra_in_nav = nh_codes - fm_codes
    
    print(f"Total unique codes in fund_master: {len(fm_codes)}")
    print(f"Total unique codes in nav_history: {len(nh_codes)}")
    print(f"Codes in fund_master MISSING from nav_history: {len(missing_in_nav)}")
    if missing_in_nav:
        print(f"Sample missing codes: {list(missing_in_nav)[:10]}")
    print(f"Extra codes in nav_history not in fund_master: {len(extra_in_nav)}")

if __name__ == "__main__":
    dfs = load_and_inspect_csvs()
    
    # Automatically match fund_master and nav_history by name
    fm_key = next((k for k in dfs if 'fund_master' in k.lower()), None)
    nh_key = next((k for k in dfs if 'nav_history' in k.lower()), None)
    
    if fm_key:
        explore_fund_master(dfs[fm_key])
    else:
        print("\nNote: 'fund_master.csv' not found in data/raw/ yet.")
        
    if fm_key and nh_key:
        validate_amfi_codes(dfs[fm_key], dfs[nh_key])
    else:
        print("Note: Both 'fund_master' and 'nav_history' are needed for cross-validation.")