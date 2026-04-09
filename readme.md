# AutoPulse — Automated Weekly E-commerce Performance Reporting Pipeline

AutoPulse is an end-to-end reporting pipeline that generates a weekly executive performance report for an e-commerce business.

It automates the full workflow:
- Data ingestion (CSV → SQLite)
- Data cleaning and validation
- KPI computation (Revenue, Orders, AOV, WoW Growth)
- Chart generation
- AI-generated executive summary (OpenAI API)
- HTML report generation
- PDF export
- One-command pipeline execution

## Why this exists
Weekly business reporting is often manual and error-prone: teams export CSVs, clean spreadsheets, build charts, and write summary emails repeatedly.

AutoPulse reduces this workflow to a single automated pipeline run.

## Features
- Synthetic dataset generator (realistic e-commerce behavior simulation)
- SQLite data storage
- Data quality logging (missing fields, invalid values, duplicates)
- Weekly KPI computation
- Automated chart generation
- AI executive summary generation
- Report output in HTML + PDF
- End-to-end pipeline runner (`pipeline.py`)

## Tech Stack
- Python
- Pandas
- SQLite
- Matplotlib
- Jinja2
- WeasyPrint (PDF export)
- OpenAI API

## Output
Generated files:
- `reports/output/report.html`
- `reports/output/report.pdf`
- `reports/output/charts/*.png`

## How to Run
### 1. Install dependencies
```bash
pip install -r requirements.txt