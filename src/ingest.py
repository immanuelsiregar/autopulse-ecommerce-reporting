import os
import sqlite3
import pandas as pd


RAW_DIR = "data/raw"
DB_PATH = "data/autopulse.db"


def ensure_data_dir():
    os.makedirs("data", exist_ok=True)


def load_csv_to_sqlite(conn, csv_path, table_name):
    df = pd.read_csv(csv_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    print(f"Loaded {csv_path} -> {table_name} ({len(df)} rows)")


def main():
    ensure_data_dir()

    conn = sqlite3.connect(DB_PATH)

    try:
        load_csv_to_sqlite(conn, f"{RAW_DIR}/products.csv", "products_raw")
        load_csv_to_sqlite(conn, f"{RAW_DIR}/orders.csv", "orders_raw")
        load_csv_to_sqlite(conn, f"{RAW_DIR}/order_items.csv", "order_items_raw")

        print(f"\nDone. Database created at: {DB_PATH}")

    finally:
        conn.close()


if __name__ == "__main__":
    main()