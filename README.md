# Mutual Fund Analytics — Day 1: Data Ingestion

## Structure
- `data/raw/` — source CSVs and downloaded NAV history
- `data/processed/` — cleaned/validated outputs
- `notebooks/` — exploratory notebooks
- `sql/` — SQL scripts
- `dashboard/` — dashboard application
- `reports/` — data-quality notes and reports

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Place the 10 supplied source CSV files in `data/raw/`. Then run:
```powershell
python live_nav_fetch.py
python data_ingestion.py
```

`live_nav_fetch.py` downloads the six configured MFapi.in schemes and writes individual CSVs plus `data/raw/nav_history.csv`.
`data_ingestion.py` profiles every CSV in `data/raw/`, prints shape/dtypes/head, explores `fund_master`, and validates master scheme codes against `nav_history`.

## Day 1 Git commands
```powershell
git init
git add .
git commit -m "Day 1: Data ingestion complete"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```
Create an empty GitHub repository first and replace the remote URL above. Never commit credentials or private data.
