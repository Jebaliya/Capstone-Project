"""Profile supplied CSV datasets and validate mutual-fund scheme-code coverage."""
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
MASTER_CANDIDATES = ("fund_master.csv", "fund_master_data.csv")
NAV_CANDIDATES = ("nav_history.csv",)

def locate_csv(candidates):
    for name in candidates:
        path = RAW_DIR / name
        if path.exists():
            return path
    return None

def find_column(df, candidates):
    lookup = {str(c).strip().lower().replace(" ", "_"): c for c in df.columns}
    for candidate in candidates:
        key = candidate.lower().replace(" ", "_")
        if key in lookup:
            return lookup[key]
    return None

def profile_all_csvs():
    csv_files = sorted(RAW_DIR.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files found in {RAW_DIR.resolve()}. Add the 10 supplied CSVs and run again.")
        return
    print(f"Found {len(csv_files)} CSV file(s) in {RAW_DIR}:")
    for path in csv_files:
        try:
            df = pd.read_csv(path, low_memory=False)
            print("\n" + "=" * 88)
            print(f"FILE: {path.name}")
            print("SHAPE:", df.shape)
            print("DTYPES:\n", df.dtypes.to_string())
            print("HEAD:\n", df.head().to_string(index=False))
            anomalies = []
            if df.empty: anomalies.append("empty dataset")
            if df.columns.duplicated().any(): anomalies.append("duplicate column names")
            if df.isna().all(axis=0).any(): anomalies.append("one or more entirely-null columns")
            if df.duplicated().any(): anomalies.append(f"{int(df.duplicated().sum())} duplicate rows")
            print("ANOMALIES:", "; ".join(anomalies) if anomalies else "No basic structural anomalies detected")
        except Exception as exc:
            print(f"Could not read {path.name}: {exc}")

def explore_master():
    path = locate_csv(MASTER_CANDIDATES)
    if path is None:
        print("\nFund master exploration skipped: fund_master.csv not found.")
        return
    df = pd.read_csv(path, low_memory=False)
    print("\n=== FUND MASTER EXPLORATION ===")
    for label, candidates in {
        "Fund houses": ["fund_house", "fund house", "amc", "fundhouse"],
        "Categories": ["category", "scheme_category", "scheme category"],
        "Sub-categories": ["sub_category", "sub category", "scheme_sub_category"],
        "Risk grades": ["risk_grade", "risk grade", "riskometer", "risk"],
    }.items():
        col = find_column(df, candidates)
        if col is None:
            print(f"{label}: column not found")
        else:
            values = sorted(df[col].dropna().astype(str).str.strip().unique().tolist())
            print(f"\n{label} ({len(values)} unique):")
            print(values)

def validate_codes():
    master_path = locate_csv(MASTER_CANDIDATES)
    nav_path = locate_csv(NAV_CANDIDATES)
    if master_path is None or nav_path is None:
        print("\nCODE VALIDATION SKIPPED: need fund_master.csv and nav_history.csv in data/raw/.")
        return

    master = pd.read_csv(master_path, low_memory=False)
    nav = pd.read_csv(nav_path, low_memory=False)
    master_code = find_column(master, ["scheme_code", "scheme code", "amfi_code", "amfi code", "code"])
    nav_code = find_column(nav, ["scheme_code", "scheme code", "amfi_code", "amfi code", "code"])
    if master_code is None or nav_code is None:
        print("\nCODE VALIDATION FAILED: scheme-code column not identified in one or both files.")
        print("Master columns:", list(master.columns))
        print("NAV columns:", list(nav.columns))
        return

    def normalize(series):
        return (series.astype("string").str.strip()
                .str.replace(r"\.0$", "", regex=True).replace("", pd.NA).dropna())

    master_codes, nav_codes = set(normalize(master[master_code])), set(normalize(nav[nav_code]))
    missing = sorted(master_codes - nav_codes)
    matched = len(master_codes & nav_codes)
    summary = [
        "# Day 1 — Data Quality Summary",
        "",
        f"- Fund-master unique scheme codes: {len(master_codes):,}",
        f"- NAV-history unique scheme codes: {len(nav_codes):,}",
        f"- Master codes present in NAV history: {matched:,}",
        f"- Master codes missing from NAV history: {len(missing):,}",
        "",
        "## Missing scheme codes",
        *([f"- `{code}`" for code in missing[:200]] if missing else ["- None"]),
        "",
        "## AMFI scheme-code note",
        "AMFI scheme codes are numeric identifiers assigned to individual mutual-fund schemes/options. Treat them as opaque keys: the digits do not reliably encode fund house, category, plan, or risk. Validate identity by joining on the full scheme code and, where available, cross-checking scheme name and ISIN.",
        "",
        "## Checks to review",
        "- Duplicate scheme codes in fund master (may indicate multiple rows or data duplication).",
        "- Null/blank scheme codes, invalid NAV values, duplicate scheme/date pairs, and unparseable dates.",
        "- Scheme-name, fund-house, and ISIN mismatches across sources.",
        "",
    ]
    out = Path("reports/day1_data_quality.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(summary), encoding="utf-8")
    print("\n".join(summary))
    print(f"\nSaved report: {out}")

def main():
    profile_all_csvs()
    explore_master()
    validate_codes()

if __name__ == "__main__":
    main()
