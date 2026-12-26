# Zippto Night Owl — redesigned Streamlit dashboard

## Run on Windows (Antigravity / VS Code)

1. Extract this ZIP into a **new** folder, for example `D:\Zippto_Dashboard_V2`.
2. Open that folder in Antigravity. Stop any older Streamlit server with Ctrl+C.
3. Use the integrated PowerShell terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8503
```

Open http://localhost:8503. Use this new port to avoid an older dashboard. No manual Pillow installation is needed. ReportLab is not required to run the dashboard; install requirements-report.txt only if you need to regenerate the PDF.

## Views
- Overview: default Night, six KPIs, weekly volume, city/store contribution chart, hourly demand and city performance.
- Unit economics: per-order economics, contribution waterfall, city revenue vs cost, store performance.
- Fee experiment: all assigned users included, filters for city and week, weekly frequency, incremental orders, group comparison, confidence interval and p-value.
- Report & audit: revised PDF, 12 questions and SQL, quality checks and bonus analyses.

## Reproduce and test

```powershell
.\.venv\Scripts\python.exe analysis.py
.\.venv\Scripts\python.exe test_dashboard.py
```

The dashboard uses supplied processed facts and user assignments; the pipeline creates them from the official raw zip. The weekly experiment charts retain the full eight-week trend for the selected city while the experiment KPI cards and group table respect the selected week.

For deployment, upload this folder's files to a new GitHub public repository (exclude .venv), then select app.py in Streamlit Community Cloud.
