"""Fetch historical live NAV data for selected mutual fund schemes from api.mfapi.in."""
import os
import requests
import pandas as pd

OUTPUT_DIR = "data/raw"
os.makedirs(OUTPUT_DIR, exist_ok=True)

SCHEMES = {
    "hdfc_top_100_direct": "125497",
    "sbi_bluechip": "119551",
    "icici_bluechip": "120503",
    "nippon_large_cap": "118632",
    "axis_bluechip": "119092",
    "kotak_bluechip": "120841",
}

def fetch_scheme_nav(scheme_name, scheme_code):
    """Download NAV history for a single AMFI scheme code and save it to data/raw."""
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    print(f"Fetching {scheme_name} ({scheme_code})...")
    
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        payload = response.json()
        
        meta = payload.get("meta", {})
        data = payload.get("data", [])
        
        if not data:
            print(f"  -> No NAV data returned for {scheme_code}.")
            return
            
        df = pd.DataFrame(data)
        df["scheme_code"] = meta.get("scheme_code", scheme_code)
        df["scheme_name"] = meta.get("scheme_name", scheme_name)
        df["fund_house"] = meta.get("fund_house", "")
        df["scheme_category"] = meta.get("scheme_category", "")
        
        output_path = os.path.join(OUTPUT_DIR, f"live_nav_{scheme_name}_{scheme_code}.csv")
        df.to_csv(output_path, index=False)
        print(f"  -> Saved {len(df)} rows to {output_path}")
        
    except requests.exceptions.RequestException as e:
        print(f"  -> Error fetching {scheme_code}: {e}")

if __name__ == "__main__":
    for name, code in SCHEMES.items():
        fetch_scheme_nav(name, code)
    print("\nFinished fetching live NAV data.")