import os
import pandas as pd

os.makedirs("data/clean", exist_ok=True)

customers = pd.read_csv("data/raw/customers.csv")
products = pd.read_csv("data/raw/products.csv")
orders = pd.read_csv("data/raw/orders.csv")

quality_log = []

# Rule 1: Standardize text casing and strip whitespace in region
messy_mask = orders["region"].notna() & (orders["region"] != orders["region"].str.strip().str.title())
messy_count = int(messy_mask.sum())
orders["region"] = orders["region"].astype(str).str.strip().str.title().replace("Nan", pd.NA)
quality_log.append({
    "issue": "Inconsistent casing and leading/trailing spaces in region",
    "rule_applied": "Applied .str.strip().str.title() to standardize region names",
    "rows_affected": messy_count
})

# Rule 2: Impute missing region from customers dimension table
missing_region_count = int(orders["region"].isna().sum())
cust_region_map = customers.set_index("customer_id")["region"].to_dict()
orders["region"] = orders["region"].fillna(orders["customer_id"].map(cust_region_map))
quality_log.append({
    "issue": "Missing (Null) region values in orders",
    "rule_applied": "Imputed missing region using matching customer_id from customers.csv",
    "rows_affected": missing_region_count
})

# Rule 3: Impute missing discount with 0.0
missing_disc_count = int(orders["discount"].isna().sum())
orders["discount"] = orders["discount"].fillna(0.0)
quality_log.append({
    "issue": "Missing (Null) discount values in orders",
    "rule_applied": "Filled missing discount values with 0.0 (no discount assumed)",
    "rows_affected": missing_disc_count
})

# Rule 4: Standardize mixed date formats (DD/MM/YYYY and YYYY-MM-DD) to ISO YYYY-MM-DD
slash_date_count = int(orders["order_date"].astype(str).str.contains("/").sum())
orders["order_date"] = pd.to_datetime(orders["order_date"], format="mixed", dayfirst=True).dt.strftime("%Y-%m-%d")
quality_log.append({
    "issue": "Inconsistent date formats (DD/MM/YYYY mixed with YYYY-MM-DD)",
    "rule_applied": "Parsed mixed dates with dayfirst=True and formatted as ISO YYYY-MM-DD",
    "rows_affected": slash_date_count
})

# Rule 5: Fix negative sales_amount values (sign entry error)
neg_sales_count = int((orders["sales_amount"] < 0).sum())
orders["sales_amount"] = orders["sales_amount"].abs()
quality_log.append({
    "issue": "Negative sales_amount values due to sign entry errors",
    "rule_applied": "Converted negative sales_amount values to positive using abs()",
    "rows_affected": neg_sales_count
})

# Rule 6: Remove duplicate order_id rows keeping the first valid occurrence
dup_count = int(orders.duplicated(subset=["order_id"]).sum())
orders = orders.drop_duplicates(subset=["order_id"], keep="first").reset_index(drop=True)
quality_log.append({
    "issue": "Duplicate order records with identical order_id",
    "rule_applied": "Removed duplicate order_id rows while retaining the first record",
    "rows_affected": dup_count
})

# Save cleaned CSVs and data quality log
customers.to_csv("data/clean/customers_clean.csv", index=False)
products.to_csv("data/clean/products_clean.csv", index=False)
orders.to_csv("data/clean/orders_clean.csv", index=False)

df_log = pd.DataFrame(quality_log)
df_log.to_csv("data/clean/data_quality_log.csv", index=False)

print("\n--- DATA QUALITY LOG ---")
print(df_log.to_string(index=False))
print(f"\nClean orders saved: {len(orders)} rows | Total Sales: {orders['sales_amount'].sum():,.2f}")
