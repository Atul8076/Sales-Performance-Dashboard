-- Star Schema DDL for SQLite (Oracle SQL equivalents noted in comments)
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_customers;
DROP TABLE IF EXISTS dim_products;

-- Dimension Table 1: Customers
CREATE TABLE dim_customers (
    customer_id   TEXT PRIMARY KEY,          -- Oracle: VARCHAR2(20) PRIMARY KEY
    customer_name TEXT NOT NULL,             -- Oracle: VARCHAR2(100) NOT NULL
    segment       TEXT NOT NULL CHECK (segment IN ('Consumer', 'Corporate', 'Home Office')),
    region        TEXT NOT NULL CHECK (region IN ('North', 'South', 'East', 'West')),
    city          TEXT NOT NULL
);

-- Dimension Table 2: Products
CREATE TABLE dim_products (
    product_id    TEXT PRIMARY KEY,          -- Oracle: VARCHAR2(20) PRIMARY KEY
    product_name  TEXT NOT NULL,             -- Oracle: VARCHAR2(100) NOT NULL
    category      TEXT NOT NULL CHECK (category IN ('Electronics', 'Furniture', 'Office Supplies', 'Clothing')),
    unit_price    REAL NOT NULL CHECK (unit_price > 0),  -- Oracle: NUMBER(10,2)
    cost_price    REAL NOT NULL CHECK (cost_price > 0)   -- Oracle: NUMBER(10,2)
);

-- Fact Table: Orders
CREATE TABLE fact_orders (
    order_id      TEXT PRIMARY KEY,          -- Oracle: VARCHAR2(20) PRIMARY KEY
    order_date    TEXT NOT NULL,             -- Oracle: DATE NOT NULL (use TO_DATE on load)
    customer_id   TEXT NOT NULL,
    product_id    TEXT NOT NULL,
    region        TEXT NOT NULL CHECK (region IN ('North', 'South', 'East', 'West')),
    quantity      INTEGER NOT NULL CHECK (quantity > 0), -- Oracle: NUMBER(5)
    discount      REAL NOT NULL CHECK (discount >= 0 AND discount <= 1),
    sales_amount  REAL NOT NULL CHECK (sales_amount >= 0),
    profit        REAL NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id),
    FOREIGN KEY (product_id)  REFERENCES dim_products(product_id)
);
