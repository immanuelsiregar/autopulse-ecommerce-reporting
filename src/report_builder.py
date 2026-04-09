import os
import sqlite3
from datetime import datetime

import pandas as pd
from jinja2 import Environment, FileSystemLoader


DB_PATH = "data/autopulse.db"
TEMPLATE_DIR = "templates"
OUTPUT_HTML = "reports/output/report.html"


def ensure_dirs():
    os.makedirs("reports/output", exist_ok=True)


def format_currency(x):
    return f"${x:,.2f}"


def format_pct(x):
    if pd.isna(x):
        return "N/A"
    return f"{x:.2f}%"


def main():
    ensure_dirs()

    conn = sqlite3.connect(DB_PATH)

    try:
        weekly_sales = pd.read_sql("SELECT * FROM kpi_weekly_sales", conn)
        top_products = pd.read_sql("SELECT * FROM kpi_top_products", conn)
        dq_log = pd.read_sql("SELECT * FROM data_quality_log", conn)

        weekly_sales["week_start"] = pd.to_datetime(weekly_sales["week_start"])
        weekly_sales = weekly_sales.sort_values("week_start")

        latest = weekly_sales.iloc[-1].to_dict()

        latest_week = {
            "week_start": latest["week_start"].strftime("%Y-%m-%d"),
            "total_revenue": format_currency(latest["total_revenue"]),
            "total_orders": int(latest["total_orders"]),
            "unique_customers": int(latest["unique_customers"]),
            "aov": format_currency(latest["aov"]),
            "revenue_wow_growth_pct": format_pct(latest["revenue_wow_growth_pct"]),
        }

       # Pull AI executive summary if available
        try:
            ai_summary_df = pd.read_sql("SELECT * FROM ai_executive_summary", conn)
            if len(ai_summary_df) > 0:
                executive_summary = ai_summary_df.iloc[0]["generated_summary"]
            else:
                raise Exception("Empty ai_executive_summary table")
        except Exception:
            executive_summary = (
                f"This week generated {latest_week['total_revenue']} in revenue across "
                f"{latest_week['total_orders']} orders. Average order value was {latest_week['aov']}. "
                f"Revenue growth vs last week: {latest_week['revenue_wow_growth_pct']}."
            )

        charts = {
            "weekly_revenue": "charts/weekly_revenue.png",
            "weekly_orders": "charts/weekly_orders.png",
            "category_revenue": "charts/category_revenue.png",
            "customer_mix": "charts/customer_mix.png",
        }

        env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
        template = env.get_template("report_template.html")

        html_content = template.render(
            generated_on=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            executive_summary=executive_summary,
            latest_week=latest_week,
            charts=charts,
            top_products=top_products.to_dict(orient="records"),
            data_quality=dq_log.to_dict(orient="records"),
        )

        with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"Report generated successfully: {OUTPUT_HTML}")

    finally:
        conn.close()


if __name__ == "__main__":
    main()