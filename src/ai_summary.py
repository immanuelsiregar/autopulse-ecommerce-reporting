import os
import sqlite3
import pandas as pd
from openai import OpenAI

DB_PATH = "data/autopulse.db"


def build_prompt(latest_week, prev_week):
    return f"""
You are a business analyst writing a weekly executive summary for an e-commerce company.

Write a concise, professional summary (max 120 words) focusing on:
- revenue and orders performance
- week-over-week changes
- customer behavior
- key category/product insights
- notable risks or anomalies

Data:

LATEST WEEK:
Revenue: {latest_week['total_revenue']:.2f}
Orders: {latest_week['total_orders']}
Unique Customers: {latest_week['unique_customers']}
AOV: {latest_week['aov']:.2f}
Revenue WoW Growth %: {latest_week['revenue_wow_growth_pct']}

PREVIOUS WEEK:
Revenue: {prev_week['total_revenue']:.2f}
Orders: {prev_week['total_orders']}
Unique Customers: {prev_week['unique_customers']}
AOV: {prev_week['aov']:.2f}

Return only the summary paragraph.
""".strip()


def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Missing OPENAI_API_KEY environment variable")

    client = OpenAI(api_key=api_key)

    conn = sqlite3.connect(DB_PATH)

    try:
        weekly_sales = pd.read_sql("SELECT * FROM kpi_weekly_sales", conn)
        weekly_sales["week_start"] = pd.to_datetime(weekly_sales["week_start"])
        weekly_sales = weekly_sales.sort_values("week_start")

        latest = weekly_sales.iloc[-1].to_dict()
        prev = weekly_sales.iloc[-2].to_dict()

        prompt = build_prompt(latest, prev)

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You write clear, business-focused weekly reports."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )

        summary_text = response.choices[0].message.content.strip()

        # Save to DB table
        summary_df = pd.DataFrame(
            [{
                "week_start": latest["week_start"].strftime("%Y-%m-%d"),
                "generated_summary": summary_text
            }]
        )

        summary_df.to_sql("ai_executive_summary", conn, if_exists="replace", index=False)

        print("AI executive summary generated successfully.\n")
        print(summary_text)

    finally:
        conn.close()


if __name__ == "__main__":
    main()