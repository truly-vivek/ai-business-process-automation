# Operational Analytics Dashboard

A small, reproducible operations dashboard built with Streamlit, Pandas and Plotly. It analyses synthetic service-desk and workflow data and presents operational KPIs, trends, category mix and team performance.

> All included records are synthetic demo data. Do not treat them as real customer or company metrics.

## Features

- KPI cards for total requests, completion rate, average resolution time and SLA attainment
- Filters for date range, team and request category
- Daily request-volume and completion trend
- Category distribution and team performance views
- CSV download of the filtered records
- Data validation for required columns and date/numeric fields

## Run locally

Use Python 3.11+.

```bash
cd analytics-dashboard
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## Data schema

The dashboard reads `data/operations.csv`. Required columns:

| Column | Meaning |
|---|---|
| request_id | Unique synthetic request identifier |
| created_at | Request creation timestamp |
| resolved_at | Resolution timestamp; blank while open |
| category | Billing, Technical, Sales or Support |
| team | Team handling the request |
| status | Open, In Progress or Resolved |
| priority | Low, Medium, High or Urgent |
| sla_met | Whether the request met its SLA target |
| customer_satisfaction | Synthetic score from 1 to 5 |

Replace the sample CSV with an authorised export that follows this schema. Remove personal or confidential data before using the dashboard.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Limitations

- The included dataset is synthetic and intended only to demonstrate the dashboard.
- SLA attainment is calculated from the supplied `sla_met` field; this project does not independently calculate contractual SLA deadlines.
- This is a local analytics demo, not a production multi-user reporting service.
