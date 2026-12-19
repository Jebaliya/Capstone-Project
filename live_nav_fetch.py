"""Download NAV history for six schemes from MFapi.in."""
from pathlib import Path
import time
import requests
import pandas as pd

BASE_URL = "https://api.mfapi.in/mf"
SCHEMES = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip",
}
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

def fetch_scheme(code: int, label: str) -> pd.DataFrame:
    url = f"{BASE_URL}/{code}"
    response = requests.get(url, timeout=45)
    response.raise_for_status()
    payload = response.json()

    if payload.get("status") == "ERROR" or not isinstance(payload.get("data"), list):
        raise ValueError(f"Unexpected MFapi response for {code}: {payload}")

    meta = payload.get("meta") or {}
    rows = payload["data"]
    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError(f"No NAV rows returned for scheme {code}")

    df["scheme_code"] = code
    df["scheme_label"] = label
    df["scheme_name"] = meta.get("scheme_name")
    df["fund_house"] = meta.get("fund_house")
    df["scheme_category"] = meta.get("scheme_category")
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df[["scheme_code", "scheme_label", "scheme_name", "fund_house",
             "scheme_category", "date", "nav"]]
    df.to_csv(RAW_DIR / f"nav_{code}.csv", index=False)
    print(f"{code} | {meta.get('scheme_name', label)} | {len(df):,} rows")
    return df

def main():
    all_frames = []
    for code, label in SCHEMES.items():
        try:
            all_frames.append(fetch_scheme(code, label))
        except Exception as exc:
            print(f"ERROR fetching {code} ({label}): {exc}")
        time.sleep(0.4)  # be polite to the public API

    if not all_frames:
        raise SystemExit("No NAV datasets were downloaded.")
    combined = pd.concat(all_frames, ignore_index=True)
    combined.to_csv(RAW_DIR / "nav_history.csv", index=False)
    print(f"\nSaved {len(combined):,} NAV rows to {RAW_DIR / 'nav_history.csv'}")
    print("Downloaded schemes:", sorted(combined["scheme_code"].dropna().unique().tolist()))

if __name__ == "__main__":
    main()
