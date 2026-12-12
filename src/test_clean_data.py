import sqlite3
import pandas as pd

orders = pd.read_csv("data/clean/orders_clean.csv")
customers = pd.read_csv("data/clean/customers_clean.csv")
products = pd.read_csv("data/clean/products_clean.csv")

conn = sqlite3.connect("data/sales.db")
sql_summary = pd.read_sql_query("SELECT COUNT(*) AS cnt, ROUND(SUM(sales_amount), 2) AS total_sales FROM fact_orders", conn)
conn.close()

results = []

def record_test(test_id, description, condition, details):
    status = "PASS" if condition else "FAIL"
    results.append({"test_id": test_id, "test_case": description, "status": status, "details": details})
    print(f"[{status}] {test_id}: {description} -> {details}")

# TC1: No duplicate order_id keys
dup_cnt = int(orders["order_id"].duplicated().sum())
record_test("TC1", "No duplicate order_id keys in cleaned orders", dup_cnt == 0, f"Duplicates found: {dup_cnt}")

# TC2: No missing required fields
null_cnt = int(orders.isna().sum().sum())
record_test("TC2", "No missing (NULL) values in required columns", null_cnt == 0, f"Total nulls: {null_cnt}")

# TC3: Valid value ranges (no negative sales_amount or zero quantity)
invalid_vals = int(((orders["sales_amount"] < 0) | (orders["quantity"] <= 0)).sum())
record_test("TC3", "All sales_amount >= 0 and quantity > 0", invalid_vals == 0, f"Invalid rows: {invalid_vals}")

# TC4: Python total sales matches SQL total sales within 0.1%
py_total = round(float(orders["sales_amount"].sum()), 2)
sql_total = round(float(sql_summary["total_sales"].iloc[0]), 2)
diff_pct = abs(py_total - sql_total) / py_total * 100
record_test("TC4", "Python total sales reconciles with SQL total sales (<0.1% diff)", diff_pct < 0.1, f"Python={py_total}, SQL={sql_total}, Diff={diff_pct:.4f}%")

# TC5: Referential integrity (every fact row matches customer & product dimensions)
orphan_cust = int((~orders["customer_id"].isin(customers["customer_id"])).sum())
orphan_prod = int((~orders["product_id"].isin(products["product_id"])).sum())
record_test("TC5", "Every fact order matches valid customer_id and product_id", (orphan_cust + orphan_prod) == 0, f"Orphan customers={orphan_cust}, Orphan products={orphan_prod}")

df_tests = pd.DataFrame(results)
df_tests.to_csv("reports/test_results.csv", index=False)
print("\nSaved reports/test_results.csv")
