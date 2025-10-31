
# Wealth Console (Streamlit)

An online console for screening and analyzing stocks/ETFs with filters, charts, and (optional) Barchart OnDemand data.

## Features
- Sidebar filters (symbol list, date range, RSI/SMA conditions)
- Screener page (filter + table + export CSV)
- Single Symbol page (price chart + indicators)
- Pluggable data layer: Barchart (preferred) with a "Demo Mode" fallback when no API key

## Quick Start (Local test)
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # put your key in .env
streamlit run app.py
```

## Deploy to Streamlit Community Cloud (free)
1. Push this folder to a GitHub repo.
2. Go to Streamlit Cloud, "New app", connect your repo.
3. Set **Secrets**: add `BARCHART_API_KEY` (optional to leave in demo).
4. Deploy.

## Deploy to Render
1. Push to GitHub.
2. Create **Web Service** on Render, pick your repo.
3. Set Build Command: `pip install -r requirements.txt`
4. Set Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
5. Add Environment Variable `BARCHART_API_KEY` (optional) and `PYTHON_VERSION=3.10.14`.

## Notes
- Without an API key, app runs in **Demo Mode** with synthetic data so you can try filters and UI now.
- When you add `BARCHART_API_KEY` to secrets, real data will load automatically.
