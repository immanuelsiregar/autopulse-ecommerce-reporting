import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt


DB_PATH = "data/autopulse.db"
OUTPUT_DIR = "reports/output/charts"


def ensure_dirs():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def plot_weekly_revenue(weekly_sales):
    plt.figure(figsize=(10, 5))
    plt.plot(weekly_sales["week_start"], weekly_sales["total_revenue"], marker="o")
    plt.title("Weekly Revenue Trend")
    plt.xlabel("Week")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/weekly_revenue.png")
    plt.close()


def plot_weekly_orders(weekly_sales):
    plt.figure(figsize=(10, 5))
    plt.bar(weekly_sales["week_start"], weekly_sales["total_orders"])
    plt.title("Weekly Orders Trend")
    plt.xlabel("Week")
    plt.ylabel("Orders")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/weekly_orders.png")
    plt.close()


def plot_category_revenue(category_perf):
    plt.figure(figsize=(8, 5))
    plt.bar(category_perf["category"], category_perf["total_revenue"])
    plt.title("Revenue by Category (All-Time)")
    plt.xlabel("Category")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/category_revenue.png")
    plt.close()


def plot_customer_mix(customer_mix):
    plt.figure(figsize=(10, 5))
    plt.plot(customer_mix["week_start"], customer_mix["new"], label="New Customers", marker="o")
    plt.plot(customer_mix["week_start"], customer_mix["returning"], label="Returning Customers", marker="o")
    plt.title("New vs Returning Customers (Weekly)")
    plt.xlabel("Week")
    plt.ylabel("Orders")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/customer_mix.png")
    plt.close()


def main():
    ensure_dirs()

    conn = sqlite3.connect(DB_PATH)

    try:
        weekly_sales = pd.read_sql("SELECT * FROM kpi_weekly_sales", conn)
        customer_mix = pd.read_sql("SELECT * FROM kpi_weekly_customer_mix", conn)
        category_perf = pd.read_sql("SELECT * FROM kpi_category_performance", conn)

        weekly_sales["week_start"] = pd.to_datetime(weekly_sales["week_start"])
        customer_mix["week_start"] = pd.to_datetime(customer_mix["week_start"])

        # Sort for plotting
        weekly_sales = weekly_sales.sort_values("week_start")
        customer_mix = customer_mix.sort_values("week_start")

        plot_weekly_revenue(weekly_sales)
        plot_weekly_orders(weekly_sales)
        plot_category_revenue(category_perf)
        plot_customer_mix(customer_mix)

        print("Charts generated successfully:")
        print(f"- {OUTPUT_DIR}/weekly_revenue.png")
        print(f"- {OUTPUT_DIR}/weekly_orders.png")
        print(f"- {OUTPUT_DIR}/category_revenue.png")
        print(f"- {OUTPUT_DIR}/customer_mix.png")

    finally:
        conn.close()


if __name__ == "__main__":
    main()