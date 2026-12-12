-- Q1: Overall KPI Summary (Reconciliation Check)
SELECT
    COUNT(order_id) AS total_orders,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(sales_amount), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(AVG(sales_amount), 2) AS avg_order_value
FROM fact_orders;

-- Q2: Monthly Sales Trend with Month-over-Month (MoM) Growth % using LAG Window Function
-- Oracle difference: Use TO_CHAR(order_date, 'YYYY-MM') instead of SUBSTR(order_date, 1, 7)
WITH monthly_sales AS (
    SELECT
        SUBSTR(order_date, 1, 7) AS sales_month,
        COUNT(order_id) AS orders_count,
        ROUND(SUM(sales_amount), 2) AS monthly_revenue,
        ROUND(SUM(profit), 2) AS monthly_profit
    FROM fact_orders
    GROUP BY SUBSTR(order_date, 1, 7)
)
SELECT
    sales_month,
    orders_count,
    monthly_revenue,
    monthly_profit,
    LAG(monthly_revenue) OVER (ORDER BY sales_month) AS prev_month_revenue,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY sales_month)) * 100.0 /
        NULLIF(LAG(monthly_revenue) OVER (ORDER BY sales_month), 0),
    2) AS mom_growth_pct
FROM monthly_sales
ORDER BY sales_month;

-- Q3: Regional Sales & Profit Margin Performance
SELECT
    o.region,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(o.sales_amount), 2) AS total_sales,
    ROUND(SUM(o.profit), 2) AS total_profit,
    ROUND(SUM(o.profit) * 100.0 / SUM(o.sales_amount), 2) AS profit_margin_pct
FROM fact_orders o
GROUP BY o.region
ORDER BY total_sales DESC;

-- Q4: Top 10 Products by Revenue with RANK Window Function
SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(o.quantity) AS units_sold,
    ROUND(SUM(o.sales_amount), 2) AS total_revenue,
    ROUND(SUM(o.profit), 2) AS total_profit,
    RANK() OVER (ORDER BY SUM(o.sales_amount) DESC) AS revenue_rank
FROM fact_orders o
JOIN dim_products p ON o.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY total_revenue DESC
LIMIT 10;

-- Q5: Sales & AOV by Category and Customer Segment
SELECT
    p.category,
    c.segment,
    COUNT(o.order_id) AS order_count,
    ROUND(SUM(o.sales_amount), 2) AS total_sales,
    ROUND(AVG(o.sales_amount), 2) AS avg_order_value
FROM fact_orders o
JOIN dim_products p ON o.product_id = p.product_id
JOIN dim_customers c ON o.customer_id = c.customer_id
GROUP BY p.category, c.segment
ORDER BY p.category, total_sales DESC;

-- Q6: Discount Tier Impact Analysis using CASE Expression
SELECT
    CASE
        WHEN discount = 0 THEN 'No Discount (0%)'
        WHEN discount <= 0.10 THEN 'Low Discount (5%-10%)'
        WHEN discount <= 0.20 THEN 'Medium Discount (15%-20%)'
        ELSE 'High Discount (>20%)'
    END AS discount_tier,
    COUNT(order_id) AS total_orders,
    ROUND(SUM(sales_amount), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales_amount), 2) AS profit_margin_pct
FROM fact_orders
GROUP BY discount_tier
ORDER BY profit_margin_pct DESC;

-- Q7: Top Customer in Each Region using DENSE_RANK
SELECT *
FROM (
    SELECT
        o.region,
        c.customer_id,
        c.customer_name,
        c.segment,
        ROUND(SUM(o.sales_amount), 2) AS customer_spend,
        DENSE_RANK() OVER (PARTITION BY o.region ORDER BY SUM(o.sales_amount) DESC) AS rnk
    FROM fact_orders o
    JOIN dim_customers c ON o.customer_id = c.customer_id
    GROUP BY o.region, c.customer_id, c.customer_name, c.segment
)
WHERE rnk = 1
ORDER BY customer_spend DESC;
