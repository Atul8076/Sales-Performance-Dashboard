import pandas as pd
import streamlit as st

st.set_page_config(page_title="Sales Performance Dashboard", layout="wide")
orders = pd.read_csv("data/clean/orders_clean.csv")
products = pd.read_csv("data/clean/products_clean.csv")
df = orders.merge(products, on="product_id", how="left")
df["year"] = pd.to_datetime(df["order_date"]).dt.year
df["month"] = pd.to_datetime(df["order_date"]).dt.to_period("M").astype(str)

st.title("📊 Sales Performance Dashboard")
st.caption("Source: data/clean/orders_clean.csv (Reconciled 3,000 Orders)")

r = st.sidebar.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
c = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
y = st.sidebar.multiselect("Year", sorted(df["year"].unique()), default=sorted(df["year"].unique()))
f = df[df["region"].isin(r) & df["category"].isin(c) & df["year"].isin(y)]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"₹{f['sales_amount'].sum():,.2f}")
c2.metric("Total Profit", f"₹{f['profit'].sum():,.2f}")
c3.metric("Total Orders", f"{len(f):,}")
c4.metric("AOV", f"₹{(f['sales_amount'].sum()/len(f) if len(f) else 0):,.2f}")
c5.metric("Margin %", f"{(f['profit'].sum()/f['sales_amount'].sum()*100 if len(f) else 0):.2f}%")

st.line_chart(f.groupby("month")["sales_amount"].sum())
st.bar_chart(f.groupby("region")["sales_amount"].sum())
st.bar_chart(f.groupby("product_name")["sales_amount"].sum().nlargest(10))
