import os
import sqlite3
import pandas as pd

os.makedirs("reports/sql_outputs", exist_ok=True)
db_path = "data/sales.db"

conn = sqlite3.connect(db_path)

# 1. Execute DDL Schema
with open("sql/schema.sql", "r") as f:
    conn.executescript(f.read())

# 2. Load Cleaned CSVs into Star Schema Tables
pd.read_csv("data/clean/customers_clean.csv").to_sql("dim_customers", conn, if_exists="append", index=False)
pd.read_csv("data/clean/products_clean.csv").to_sql("dim_products", conn, if_exists="append", index=False)
pd.read_csv("data/clean/orders_clean.csv").to_sql("fact_orders", conn, if_exists="append", index=False)

# 3. Run all SQL queries and save each output as CSV
with open("sql/queries.sql", "r") as f:
    raw_sql = f.read()

queries = [q.strip() for q in raw_sql.split(";") if q.strip()]
query_names = [
    "q1_kpi_summary",
    "q2_monthly_trend_mom",
    "q3_regional_performance",
    "q4_top10_products",
    "q5_category_segment",
    "q6_discount_impact",
    "q7_top_customer_per_region",
]

for name, q in zip(query_names, queries):
    df_res = pd.read_sql_query(q, conn)
    out_file = f"reports/sql_outputs/{name}.csv"
    df_res.to_csv(out_file, index=False)
    print(f"\n=== {name.upper()} ===")
    print(df_res.to_string(index=False))

conn.close()
