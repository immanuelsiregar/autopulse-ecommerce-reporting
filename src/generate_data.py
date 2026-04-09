import os
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from faker import Faker


def ensure_dirs():
    os.makedirs("data/raw", exist_ok=True)


def generate_products(n_products=200, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    fake = Faker()

    categories = [
        "Electronics",
        "Fashion",
        "Beauty",
        "Home",
        "Sports",
        "Books",
        "Toys",
        "Groceries",
    ]

    products = []
    for i in range(1, n_products + 1):
        category = random.choice(categories)

        # category-based pricing realism
        if category == "Electronics":
            base_price = round(random.uniform(50, 1200), 2)
        elif category == "Fashion":
            base_price = round(random.uniform(10, 200), 2)
        elif category == "Beauty":
            base_price = round(random.uniform(5, 80), 2)
        elif category == "Home":
            base_price = round(random.uniform(15, 400), 2)
        elif category == "Sports":
            base_price = round(random.uniform(10, 300), 2)
        elif category == "Books":
            base_price = round(random.uniform(5, 40), 2)
        elif category == "Toys":
            base_price = round(random.uniform(5, 120), 2)
        else:  # Groceries
            base_price = round(random.uniform(1, 30), 2)

        products.append(
            {
                "product_id": f"P{i:04d}",
                "product_name": fake.catch_phrase(),
                "category": category,
                "base_price": base_price,
            }
        )

    return pd.DataFrame(products)


def generate_customers(n_customers=5000, seed=42):
    random.seed(seed)
    fake = Faker()

    customers = []
    for i in range(1, n_customers + 1):
        customers.append(
            {
                "customer_id": f"C{i:05d}",
                "customer_name": fake.name(),
                "email": fake.email(),
                "signup_date": fake.date_between(start_date="-2y", end_date="today"),
            }
        )

    return pd.DataFrame(customers)


def generate_orders(
    customers_df,
    products_df,
    n_orders=30000,
    start_date=None,
    end_date=None,
    seed=42,
):
    random.seed(seed)
    np.random.seed(seed)

    if start_date is None:
        start_date = datetime.now() - timedelta(days=365)

    if end_date is None:
        end_date = datetime.now()

    regions = ["Jakarta", "Bali", "Surabaya", "Bandung", "Singapore", "Kuala Lumpur"]
    payment_methods = ["card", "bank_transfer", "ewallet", "cod"]
    statuses = ["completed", "completed", "completed", "cancelled", "refunded"]

    # Make sure signup_date is datetime
    customers_df["signup_date"] = pd.to_datetime(customers_df["signup_date"])

    customer_ids = customers_df["customer_id"].tolist()
    product_ids = products_df["product_id"].tolist()
    base_price_map = dict(zip(products_df["product_id"], products_df["base_price"]))

    # Customer signup lookup
    signup_map = dict(zip(customers_df["customer_id"], customers_df["signup_date"]))

    orders = []
    order_items = []

    # Track customer order counts for realistic repeat behavior
    customer_order_counts = {cid: 0 for cid in customer_ids}

    for i in range(1, n_orders + 1):
        order_id = f"O{i:06d}"

        # Random date in range
        days_range = (end_date - start_date).days
        order_date = start_date + timedelta(days=random.randint(0, days_range))

        # Eligible customers are only those who have signed up by this order date
        eligible_customers = [cid for cid in customer_ids if signup_map[cid] <= order_date]

        # If no eligible customers exist yet (early dates), fallback to earliest signup customers
        if len(eligible_customers) == 0:
            eligible_customers = customer_ids[:50]

        # Weighted selection:
        # 65% normal random selection, 35% biased toward repeat buyers
        if random.random() < 0.65:
            customer_id = random.choice(eligible_customers)
        else:
            weights = [1 + (customer_order_counts[cid] * 0.6) for cid in eligible_customers]
            customer_id = random.choices(eligible_customers, weights=weights, k=1)[0]

        customer_order_counts[customer_id] += 1

        # Weekend boost simulation
        if order_date.weekday() >= 5:
            region = random.choices(regions, weights=[40, 15, 15, 10, 10, 10])[0]
        else:
            region = random.choices(regions, weights=[35, 10, 20, 15, 10, 10])[0]

        payment_method = random.choices(payment_methods, weights=[40, 30, 20, 10])[0]
        status = random.choice(statuses)

        # Order contains 1-5 items
        n_items = random.randint(1, 5)
        chosen_products = random.choices(product_ids, k=n_items)

        total_amount = 0

        for p in chosen_products:
            qty = random.randint(1, 3)

            # price variation around base price
            unit_price = base_price_map[p] * random.uniform(0.85, 1.15)
            unit_price = round(unit_price, 2)

            line_total = qty * unit_price
            total_amount += line_total

            order_items.append(
                {
                    "order_id": order_id,
                    "product_id": p,
                    "quantity": qty,
                    "unit_price": unit_price,
                }
            )

        total_amount = round(total_amount, 2)

        # Cancelled/refunded orders lose value (simulate refunds)
        if status == "cancelled":
            total_amount = 0
        elif status == "refunded":
            total_amount = round(total_amount * random.uniform(0.2, 0.8), 2)

        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "order_date": order_date.strftime("%Y-%m-%d"),
                "region": region,
                "payment_method": payment_method,
                "order_status": status,
                "total_amount": total_amount,
            }
        )

    return pd.DataFrame(orders), pd.DataFrame(order_items)

def inject_data_quality_issues(orders_df, order_items_df, seed=42):
    random.seed(seed)

    # introduce missing region in 0.5% of rows
    n_missing = int(len(orders_df) * 0.005)
    missing_idx = random.sample(range(len(orders_df)), n_missing)
    orders_df.loc[missing_idx, "region"] = None

    # introduce invalid payment_method in 0.3%
    n_invalid = int(len(orders_df) * 0.003)
    invalid_idx = random.sample(range(len(orders_df)), n_invalid)
    orders_df.loc[invalid_idx, "payment_method"] = "???"

    # introduce duplicate order_item rows (0.2%)
    n_dupes = int(len(order_items_df) * 0.002)
    dupes = order_items_df.sample(n_dupes, random_state=seed)
    order_items_df = pd.concat([order_items_df, dupes], ignore_index=True)

    return orders_df, order_items_df


def main():
    ensure_dirs()

    print("Generating products...")
    products_df = generate_products(n_products=200)

    print("Generating customers...")
    customers_df = generate_customers(n_customers=5000)

    print("Generating orders + order_items...")
    orders_df, order_items_df = generate_orders(
        customers_df,
        products_df,
        n_orders=30000
    )

    print("Injecting data quality issues...")
    orders_df, order_items_df = inject_data_quality_issues(orders_df, order_items_df)

    print("Saving CSVs...")
    products_df.to_csv("data/raw/products.csv", index=False)
    orders_df.to_csv("data/raw/orders.csv", index=False)
    order_items_df.to_csv("data/raw/order_items.csv", index=False)

    print("Done.")
    print("Generated:")
    print("- data/raw/products.csv")
    print("- data/raw/orders.csv")
    print("- data/raw/order_items.csv")


if __name__ == "__main__":
    main()