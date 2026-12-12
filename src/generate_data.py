import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

os.makedirs("data/raw", exist_ok=True)

# 1. Customers Dimension Table (200 customers)
regions = ["North", "South", "East", "West"]
segments = ["Consumer", "Corporate", "Home Office"]
cities_by_region = {
    "North": ["Delhi", "Ghaziabad", "Lucknow", "Jaipur"],
    "South": ["Bengaluru", "Chennai", "Hyderabad", "Kochi"],
    "East": ["Kolkata", "Patna", "Bhubaneswar", "Varanasi"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
}

customers = []
for i in range(1, 201):
    cust_id = f"CUST-{i:04d}"
    region = random.choice(regions)
    city = random.choice(cities_by_region[region])
    segment = random.choices(segments, weights=[0.5, 0.3, 0.2])[0]
    customers.append({
        "customer_id": cust_id,
        "customer_name": f"Customer_{i:04d}",
        "segment": segment,
        "region": region,
        "city": city,
    })

df_customers = pd.DataFrame(customers)

# 2. Products Dimension Table (40 products across 4 categories)
categories = {
    "Electronics": ["Wireless Mouse", "Mechanical Keyboard", "USB-C Hub", "Noise Cancelling Headphones", "27-inch Monitor", "Webcam HD", "Portable SSD 1TB", "Bluetooth Speaker", "Smartwatch", "Laptop Stand"],
    "Furniture": ["Ergonomic Chair", "Standing Desk", "Bookshelf 5-Tier", "LED Desk Lamp", "Study Table", "Filing Cabinet", "Visitor Chair", "Wall Shelf", "Monitor Riser", "Footrest"],
    "Office Supplies": ["A4 Paper Ream", "Gel Pen Pack", "Spiral Notebook", "Whiteboard Marker", "Desk Organizer", "Stapler Heavy Duty", "Sticky Notes Pack", "File Folder Set", "Calculator", "Paper Shredder"],
    "Clothing": ["Cotton Polo T-Shirt", "Formal Shirt", "Denim Jeans", "Running Shoes", "Winter Jacket", "Backpack 30L", "Sports Cap", "Casual Sneakers", "Hoodie", "Travel Duffel"],
}

price_ranges = {
    "Electronics": (800, 25000),
    "Furniture": (1200, 18000),
    "Office Supplies": (100, 2500),
    "Clothing": (500, 4500),
}

products = []
prod_idx = 1
for cat, items in categories.items():
    for item in items:
        prod_id = f"PROD-{prod_idx:03d}"
        low, high = price_ranges[cat]
        unit_price = round(random.uniform(low, high), 2)
        cost_price = round(unit_price * random.uniform(0.55, 0.78), 2)
        products.append({
            "product_id": prod_id,
            "product_name": item,
            "category": cat,
            "unit_price": unit_price,
            "cost_price": cost_price,
        })
        prod_idx += 1

df_products = pd.DataFrame(products)

# 3. Orders Fact Table (3,000 rows + injected data issues)
start_date = datetime(2024, 1, 1)
end_date = datetime(2025, 12, 31)
days_between = (end_date - start_date).days

orders = []
for i in range(1, 3001):
    order_id = f"ORD-{10000 + i}"
    cust = df_customers.sample(1, random_state=SEED + i).iloc[0]
    prod = df_products.sample(1, random_state=SEED + i * 2).iloc[0]

    order_date = start_date + timedelta(days=random.randint(0, days_between))
    quantity = random.choices([1, 2, 3, 4, 5], weights=[0.45, 0.25, 0.15, 0.10, 0.05])[0]
    discount = random.choices([0.0, 0.05, 0.10, 0.15, 0.20, 0.30], weights=[0.35, 0.20, 0.20, 0.10, 0.10, 0.05])[0]

    gross_sales = prod["unit_price"] * quantity
    sales_amount = round(gross_sales * (1 - discount), 2)
    profit = round(sales_amount - (prod["cost_price"] * quantity), 2)

    orders.append({
        "order_id": order_id,
        "order_date": order_date.strftime("%Y-%m-%d"),
        "customer_id": cust["customer_id"],
        "product_id": prod["product_id"],
        "region": cust["region"],
        "quantity": quantity,
        "discount": discount,
        "sales_amount": sales_amount,
        "profit": profit,
    })

df_orders = pd.DataFrame(orders)

# Inject issues: duplicates, missing values, negative amounts, bad date formats, messy text
duplicates = df_orders.sample(35, random_state=SEED)
df_orders = pd.concat([df_orders, duplicates], ignore_index=True)

null_region_idx = np.random.choice(df_orders.index, size=25, replace=False)
df_orders.loc[null_region_idx, "region"] = np.nan

null_discount_idx = np.random.choice(df_orders.index, size=15, replace=False)
df_orders.loc[null_discount_idx, "discount"] = np.nan

neg_sales_idx = np.random.choice(df_orders.index, size=20, replace=False)
df_orders.loc[neg_sales_idx, "sales_amount"] = -df_orders.loc[neg_sales_idx, "sales_amount"].abs()

bad_date_idx = np.random.choice(df_orders.index, size=30, replace=False)
for idx in bad_date_idx:
    dt = pd.to_datetime(df_orders.loc[idx, "order_date"])
    df_orders.loc[idx, "order_date"] = dt.strftime("%d/%m/%Y")

messy_text_idx = np.random.choice(df_orders.dropna(subset=["region"]).index, size=25, replace=False)
df_orders.loc[messy_text_idx, "region"] = df_orders.loc[messy_text_idx, "region"].apply(
    lambda x: f"  {x.lower()} "
)

df_orders = df_orders.sample(frac=1, random_state=SEED).reset_index(drop=True)

df_customers.to_csv("data/raw/customers.csv", index=False)
df_products.to_csv("data/raw/products.csv", index=False)
df_orders.to_csv("data/raw/orders.csv", index=False)

print("Raw files generated:", len(df_customers), "customers,", len(df_products), "products,", len(df_orders), "orders")
