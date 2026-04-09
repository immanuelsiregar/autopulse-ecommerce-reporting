import sqlite3
import pandas as pd


DB_PATH = "data/autopulse.db"


def main():
    conn = sqlite3.connect(DB_PATH)

    try:
        orders = pd.read_sql("SELECT * FROM orders_clean", conn)
        order_items = pd.read_sql("SELECT * FROM order_items_clean", conn)
        products = pd.read_sql("SELECT * FROM products_clean", conn)

        # Ensure datetime
        orders["order_date"] = pd.to_datetime(orders["order_date"])

        # Add week start column (Monday)
        orders["week_start"] = orders["order_date"].dt.to_period("W").apply(lambda r: r.start_time)

        # ----------------------------
        # WEEKLY SALES KPIs
        # ----------------------------
        weekly_sales = (
            orders.groupby("week_start")
            .agg(
                total_revenue=("total_amount", "sum"),
                total_orders=("order_id", "count"),
                unique_customers=("customer_id", "nunique"),
            )
            .reset_index()
            .sort_values("week_start")
        )

        weekly_sales["aov"] = weekly_sales["total_revenue"] / weekly_sales["total_orders"]
        weekly_sales["revenue_wow_growth_pct"] = weekly_sales["total_revenue"].pct_change() * 100
        weekly_sales["orders_wow_growth_pct"] = weekly_sales["total_orders"].pct_change() * 100

        # ----------------------------
        # NEW VS RETURNING CUSTOMERS
        # ----------------------------
        first_order = (
            orders.groupby("customer_id")["order_date"]
            .min()
            .reset_index()
            .rename(columns={"order_date": "first_order_date"})
        )

        orders_with_first = orders.merge(first_order, on="customer_id", how="left")
        orders_with_first["customer_type"] = orders_with_first.apply(
            lambda row: "new" if row["order_date"] == row["first_order_date"] else "returning",
            axis=1
        )

        weekly_customer_mix = (
            orders_with_first.groupby(["week_start", "customer_type"])
            .agg(order_count=("order_id", "count"))
            .reset_index()
        )

        weekly_customer_mix_pivot = (
            weekly_customer_mix.pivot(index="week_start", columns="customer_type", values="order_count")
            .fillna(0)
            .reset_index()
        )

        if "new" not in weekly_customer_mix_pivot.columns:
            weekly_customer_mix_pivot["new"] = 0
        if "returning" not in weekly_customer_mix_pivot.columns:
            weekly_customer_mix_pivot["returning"] = 0

        weekly_customer_mix_pivot["repeat_customer_rate"] = (
            weekly_customer_mix_pivot["returning"] /
            (weekly_customer_mix_pivot["new"] + weekly_customer_mix_pivot["returning"])
        ) * 100

        # ----------------------------
        # TOP PRODUCTS (ALL TIME)
        # ----------------------------
        items_with_products = order_items.merge(products, on="product_id", how="left")

        product_perf = (
            items_with_products.assign(line_revenue=items_with_products["quantity"] * items_with_products["unit_price"])
            .groupby(["product_id", "product_name", "category"])
            .agg(
                total_units=("quantity", "sum"),
                total_revenue=("line_revenue", "sum")
            )
            .reset_index()
            .sort_values("total_revenue", ascending=False)
        )

        top_products = product_perf.head(10)

        # ----------------------------
        # TOP CATEGORIES (ALL TIME)
        # ----------------------------
        category_perf = (
            product_perf.groupby("category")
            .agg(
                total_units=("total_units", "sum"),
                total_revenue=("total_revenue", "sum")
            )
            .reset_index()
            .sort_values("total_revenue", ascending=False)
        )

        # ----------------------------
        # SAVE KPI TABLES
        # ----------------------------
        weekly_sales.to_sql("kpi_weekly_sales", conn, if_exists="replace", index=False)
        weekly_customer_mix_pivot.to_sql("kpi_weekly_customer_mix", conn, if_exists="replace", index=False)
        top_products.to_sql("kpi_top_products", conn, if_exists="replace", index=False)
        category_perf.to_sql("kpi_category_performance", conn, if_exists="replace", index=False)

        print("KPI calculation complete. Saved tables:")
        print("- kpi_weekly_sales")
        print("- kpi_weekly_customer_mix")
        print("- kpi_top_products")
        print("- kpi_category_performance")

        print("\nPreview: Weekly Sales KPIs")
        print(weekly_sales.tail(5))

        print("\nPreview: Customer Mix KPIs")
        print(weekly_customer_mix_pivot.tail(5))

        print("\nPreview: Top Products")
        print(top_products.head(5))

        print("\nPreview: Category Performance")
        print(category_perf)

    finally:
        conn.close()


if __name__ == "__main__":
    main()