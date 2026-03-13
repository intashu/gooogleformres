# Professional Streamlit Feedback Dashboard

A polished auto-refreshing Streamlit dashboard for your Google Sheet training feedback form.

## Features
- professional dark UI inspired by the sample screenshot
- live refresh every 5 seconds by default
- works with either:
  - Google Sheet CSV export URL
  - Google Apps Script JSON endpoint
- KPI cards, live gauge, progress-summary bars, response trend, qualitative feedback, and participant table
- CSV export of the current response view

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Recommended source mode
### Option A: Google Sheet CSV
Use this when the sheet/tab can be exported as CSV.
The app already includes your default Sheet ID and GID.

### Option B: Apps Script JSON
Use this if the Google Sheet is private.
Paste your Apps Script web app URL in the sidebar.

## Deploy
### Streamlit Community Cloud
1. Push `app.py` and `requirements.txt` to GitHub
2. Create a new Streamlit app
3. Select `app.py`
4. Deploy

### VPS / Server
1. Install dependencies
2. Run:
```bash
streamlit run app.py --server.port 8501 --server.address 127.0.0.1
```
3. Put Nginx in front of Streamlit
4. Point `dashboard.spcefun.org` to the server IP

## Notes
- `st.cache_data(ttl=2)` keeps the dashboard responsive while still allowing 5-second refreshes.
- If the Google Sheet is not publicly exportable, use Apps Script JSON instead.
