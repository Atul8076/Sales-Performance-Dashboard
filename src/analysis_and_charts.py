import json
import os
import matplotlib.pyplot as plt
import pandas as pd

os.makedirs("reports/charts", exist_ok=True)

# Load cleaned datasets
orders = pd.read_csv("data/clean/orders_clean.csv")
products = pd.read_csv("data/clean/products_clean.csv")
customers = pd.read_csv("data/clean/customers_clean.csv")

# Merge for rich analysis
df = orders.merge(products, on="product_id", how="left").merge(
    customers[["customer_id", "segment", "city"]], on="customer_id", how="left"
)
df["order_date"] = pd.to_datetime(df["order_date"])
df["month"] = df["order_date"].dt.to_period("M").astype(str)

# Assumption: Profit margin is calculated as (Total Profit / Total Sales) * 100
total_sales = round(float(df["sales_amount"].sum()), 2)
total_profit = round(float(df["profit"].sum()), 2)
total_orders = int(len(df))
total_units = int(df["quantity"].sum())
aov = round(total_sales / total_orders, 2)
profit_margin = round((total_profit / total_sales) * 100, 2)

monthly = df.groupby("month")["sales_amount"].sum().reset_index().sort_values("month")
monthly["mom_growth"] = monthly["sales_amount"].pct_change() * 100
latest_mom = round(float(monthly["mom_growth"].iloc[-1]), 2)

kpis = {
    "total_sales": total_sales,
    "total_profit": total_profit,
    "total_orders": total_orders,
    "total_units_sold": total_units,
    "average_order_value": aov,
    "profit_margin_pct": profit_margin,
    "latest_month_mom_growth_pct": latest_mom,
}

with open("reports/kpis.json", "w") as f:
    json.dump(kpis, f, indent=4)

print("Saved KPIs:", json.dumps(kpis, indent=2))

# Chart 1: Monthly Sales Trend (Line Chart)
plt.figure(figsize=(11, 5))
plt.plot(monthly["month"], monthly["sales_amount"] / 1e5, marker="o", linewidth=2, color="#1f77b4")
plt.title("Monthly Sales Revenue Trend (2024 - 2025)", fontsize=13, fontweight="bold")
plt.xlabel("Month")
plt.ylabel("Sales Revenue (in Lakhs)")
plt.xticks(rotation=45, ha="right")
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("reports/charts/01_monthly_sales_trend.png", dpi=150)
plt.close()

# Chart 2: Sales & Profit by Region (Bar Chart)
reg_df = df.groupby("region")[["sales_amount", "profit"]].sum().sort_values("sales_amount", ascending=False)
ax = (reg_df / 1e5).plot(kind="bar", figsize=(8, 5), color=["#2b5c8f", "#4caf50"])
plt.title("Total Sales & Profit by Region", fontsize=13, fontweight="bold")
plt.xlabel("Region")
plt.ylabel("Amount (in Lakhs)")
plt.xticks(rotation=0)
plt.legend(["Total Sales", "Total Profit"])
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("reports/charts/02_sales_by_region.png", dpi=150)
plt.close()

# Chart 3: Sales by Product Category (Bar Chart)
cat_df = df.groupby("category")["sales_amount"].sum().sort_values(ascending=True)
plt.figure(figsize=(8, 5))
(cat_df / 1e5).plot(kind="barh", color="#ff7f0e")
plt.title("Total Sales Revenue by Product Category", fontsize=13, fontweight="bold")
plt.xlabel("Sales Revenue (in Lakhs)")
plt.ylabel("Category")
plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("reports/charts/03_sales_by_category.png", dpi=150)
plt.close()

# Chart 4: Top 10 Products by Revenue (Problem/Focus Area)
top10 = df.groupby("product_name")["sales_amount"].sum().nlargest(10).sort_values(ascending=True)
plt.figure(figsize=(9, 5))
(top10 / 1e5).plot(kind="barh", color="#6a3d9a")
plt.title("Top 10 Revenue-Generating Products", fontsize=13, fontweight="bold")
plt.xlabel("Sales Revenue (in Lakhs)")
plt.ylabel("Product Name")
plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("reports/charts/04_top10_products.png", dpi=150)
plt.close()

print("4 charts saved successfully in reports/charts/")
