# Zippto Night Owl | Delivery intelligence

## Submission links

| Deliverable | Link |
| :--- | :--- |
| Live Dashboard | [Open Dashboard](https://manojbari007-zippto-night-owl-dashboard-app-we4g1a.streamlit.app/) |
| GitHub Repository | [View Repository](https://github.com/manojbari007/zippto-night-owl-dashboard) |
| Business Report | [View Report](https://github.com/manojbari007/zippto-night-owl-dashboard/blob/main/outputs/Zippto_Night_Owl_Final_Report.pdf) |
| SQL Queries | [View SQL](https://github.com/manojbari007/zippto-night-owl-dashboard/blob/main/answers.sql) |

# Start here

See [START_HERE.md](START_HERE.md) for the redesigned dashboard and exact Windows launch commands. Install requirements-report.txt only to regenerate the PDF.

A reproducible analysis of the India AI Open Round 2 Zippto v1.1 dataset. Decision: do not expand the blanket free-delivery policy; test targeted, financially disciplined night operations.

## Run the dashboard locally

Requires Python 3.11+ and the included processed data and JSON results.

Windows PowerShell:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The UI exposes city, IST hour band, post-launch week, experiment group, and store filters, drill-downs, the full experiment, data quality, 12 answers, and bonus insights. Report: [Zippto Night Owl Report](outputs/Zippto_Night_Owl_Final_Report.pdf).

## Reproduce from the official data

```bash
python analysis.py
python make_report_revised.py
python test_dashboard.py
```

The first command downloads the official dataset from the link specified in the brief, unless `data/raw/orders.csv` already exists. To use a local extracted original dataset: `python analysis.py "C:/path/to/extracted/data"`. Do not edit the original CSVs. The official dataset contains customer/order identifiers; the package includes the required cleaned post-launch fact, not raw data.

- `analysis.py`: canonicalize UTC/IST and cities, confirm equivalent duplicate IDs, clean test and non-delivered rows, link refund suffixes, calculate economics with full store-night calendar, execute SQLite queries and user-level experiment inference.
- `answers.sql`: 12 executable SQL queries used in the report.
- `data/orders_post.parquet`: cleaned post-launch fact for the dashboard.
- `data/store_nights.csv`: complete 896-store-night calendar (16 enabled stores x 56 nights).
- `outputs/answers.json`: results plus exact SQL; `quality.json`: audit; `experiment.json`: randomization, effect sizes, intervals, novelty, forecast.
- `make_report_revised.py`: reproducible 12-page report, including CFO memo on page 1.
- `test_dashboard.py`: reconciliation, SQL/dashboard consistency, filter and empty-state checks.

## Key definitions

- Night: [00:00, 04:00) IST; everything else is day. Weeks 9–16: September 28 through November 22, 2026.
- Data cleaning: normalize time and city before removing duplicate order IDs. Refund rows are not delivered orders but their negative GMV is linked using the -R ID suffix.
- Net GMV = GMV minus matched refunds. Primary contribution follows the official sheet: 22% × (GMV − discount) + delivery fee − rider cost by local hour − INR 7 packaging − night store cost.
- Store fixed cost applies to every enabled store-night. Active-night costs are allocated evenly across orders in the original store-night. Idle night costs, if present, are included in all-group night views; none are observed.
- Repeat rate on dashboard refers to repeat customers within current filter scope. Select night only for official night repeat rate.
- Experiment outcomes use all 42,000 randomly assigned users, including zero-order users. The full cohort experiment is intentionally not changed by order filters. Conversion means at least one delivered night order, not session conversion.
- Margin confidence intervals are descriptive given shared costs. No multiple-testing adjustment; frequency is the main endpoint.
- Bonus: recent four-week mean forecasting with illustrative uncertainty, descriptive daytime spillover, and a deterministic ask-the-data query lookup.

## Verified results

316,981 delivered orders across 16 weeks; 173,726 post-launch, 29,343 night orders (16.89%). Night margin -INR 21.52/order, day +INR 97.17. Free delivery night order frequency +14.85%, but lift fades by week 16; fully allocated margin worsens. See report for all 12 questions and SQL.

## Streamlit Community Cloud

1. Create a **new public GitHub repository**, after the challenge unlock date. Upload this entire directory's contents (including hidden `.streamlit`, data, and outputs); do not upload .venv or raw data.
2. Sign in to https://share.streamlit.io/ with GitHub, select Create app and your repository; main file: `app.py`, branch: `main`. Deploy.
3. Test the resulting Streamlit URL in an incognito/private window without login. The report link can be the PDF file in the public repository. Verify filters and submission URLs before submitting.
4. Review and understand the analysis independently. The challenge allows AI, but you must be able to explain the decisions and honestly acknowledge assistance.

Data source: official Zippto Night Owl v1.1 dataset supplied in the challenge brief. No fabricated data.
