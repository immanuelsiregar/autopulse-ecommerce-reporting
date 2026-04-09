import sqlite3
import pandas as pd


DB_PATH = "data/autopulse.db"


VALID_PAYMENT_METHODS = {"card", "bank_transfer", "ewallet", "cod"}
VALID_STATUSES = {"completed", "cancelled", "refunded"}


def log_issue(logs, table_name, issue_type, issue_count, notes=""):
    logs.append(
        {
            "table_name": table_name,
            "issue_type": issue_type,
            "issue_count": int(issue_count),
            "notes": notes,
        }
    )


def main():
    conn = sqlite3.connect(DB_PATH)

    logs = []

    try:
        products = pd.read_sql("SELECT * FROM products_raw", conn)
        orders = pd.read_sql("SELECT * FROM orders_raw", conn)
        order_items = pd.read_sql("SELECT * FROM order_items_raw", conn)

        # ----------------------------
        # PRODUCTS CLEANING
        # ----------------------------
        before_products = len(products)
        products = products.drop_duplicates(subset=["product_id"])
        after_products = len(products)

        if after_products < before_products:
            log_issue(
                logs,
                "products_raw",
                "duplicate_product_id_removed",
                before_products - after_products,
            )

        # ----------------------------
        # ORDERS CLEANING
        # ----------------------------
        before_orders = len(orders)

        # missing region
        missing_region_count = orders["region"].isna().sum()
        if missing_region_count > 0:
            log_issue(
                logs,
                "orders_raw",
                "missing_region",
                missing_region_count,
                notes="Filled missing regions with 'Unknown'",
            )
            orders["region"] = orders["region"].fillna("Unknown")

        # invalid payment method
        invalid_payment_mask = ~orders["payment_method"].isin(VALID_PAYMENT_METHODS)
        invalid_payment_count = invalid_payment_mask.sum()
        if invalid_payment_count > 0:
            log_issue(
                logs,
                "orders_raw",
                "invalid_payment_method",
                invalid_payment_count,
                notes="Replaced invalid payment methods with 'Unknown'",
            )
            orders.loc[invalid_payment_mask, "payment_method"] = "Unknown"

        # invalid order status
        invalid_status_mask = ~orders["order_status"].isin(VALID_STATUSES)
        invalid_status_count = invalid_status_mask.sum()
        if invalid_status_count > 0:
            log_issue(
                logs,
                "orders_raw",
                "invalid_order_status",
                invalid_status_count,
                notes="Dropped rows with invalid status",
            )
            orders = orders[~invalid_status_mask]

        # parse date
        orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
        bad_date_count = orders["order_date"].isna().sum()
        if bad_date_count > 0:
            log_issue(
                logs,
                "orders_raw",
                "invalid_order_date",
                bad_date_count,
                notes="Dropped rows with invalid dates",
            )
            orders = orders.dropna(subset=["order_date"])

        # drop duplicate order_id (keep first)
        before_dupe_drop = len(orders)
        orders = orders.drop_duplicates(subset=["order_id"])
        after_dupe_drop = len(orders)

        if after_dupe_drop < before_dupe_drop:
            log_issue(
                logs,
                "orders_raw",
                "duplicate_order_id_removed",
                before_dupe_drop - after_dupe_drop,
            )

        after_orders = len(orders)

        if after_orders < before_orders:
            log_issue(
                logs,
                "orders_raw",
                "rows_dropped_total",
                before_orders - after_orders,
                notes="Rows dropped due to invalid fields",
            )

        # ----------------------------
        # ORDER ITEMS CLEANING
        # ----------------------------
        before_items = len(order_items)

        # drop duplicates
        order_items = order_items.drop_duplicates()

        after_items = len(order_items)
        if after_items < before_items:
            log_issue(
                logs,
                "order_items_raw",
                "duplicate_rows_removed",
                before_items - after_items,
            )

        # remove items with non-positive qty or price
        bad_qty_mask = order_items["quantity"] <= 0
        bad_price_mask = order_items["unit_price"] <= 0

        bad_qty_count = bad_qty_mask.sum()
        bad_price_count = bad_price_mask.sum()

        if bad_qty_count > 0:
            log_issue(
                logs,
                "order_items_raw",
                "invalid_quantity",
                bad_qty_count,
                notes="Dropped rows with quantity <= 0",
            )
            order_items = order_items[~bad_qty_mask]

        if bad_price_count > 0:
            log_issue(
                logs,
                "order_items_raw",
                "invalid_unit_price",
                bad_price_count,
                notes="Dropped rows with unit_price <= 0",
            )
            order_items = order_items[~bad_price_mask]

        # ----------------------------
        # SAVE CLEAN TABLES
        # ----------------------------
        products.to_sql("products_clean", conn, if_exists="replace", index=False)
        orders.to_sql("orders_clean", conn, if_exists="replace", index=False)
        order_items.to_sql("order_items_clean", conn, if_exists="replace", index=False)

        # save data quality log
        dq_log = pd.DataFrame(logs)
        dq_log.to_sql("data_quality_log", conn, if_exists="replace", index=False)

        print("Cleaning complete.")
        print("Saved cleaned tables:")
        print("- products_clean")
        print("- orders_clean")
        print("- order_items_clean")
        print("- data_quality_log")

        if len(dq_log) > 0:
            print("\nData Quality Issues Found:")
            print(dq_log)

        else:
            print("\nNo data quality issues detected.")

    finally:
        conn.close()


if __name__ == "__main__":
    main()