-- Retail Sales Analytics | SQLite-compatible SQL
-- Import retail_sales.csv as table: retail_sales.

-- 1. Executive KPIs
SELECT COUNT(DISTINCT order_id) AS orders, COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(sales),2) AS revenue, ROUND(SUM(profit),2) AS profit,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(sales),0),2) AS profit_margin_pct,
       ROUND(SUM(sales)*1.0/COUNT(DISTINCT order_id),2) AS average_order_value
FROM retail_sales;

-- 2. Monthly revenue and profit trend
SELECT SUBSTR(order_date,1,7) AS year_month, ROUND(SUM(sales),2) AS revenue,
       ROUND(SUM(profit),2) AS profit, COUNT(DISTINCT order_id) AS orders
FROM retail_sales GROUP BY 1 ORDER BY 1;

-- 3. Category performance and revenue ranking
WITH category AS (
 SELECT category, SUM(sales) revenue, SUM(profit) profit, SUM(quantity) units
 FROM retail_sales GROUP BY category
)
SELECT category, ROUND(revenue,2) revenue, ROUND(profit,2) profit, units,
       ROUND(100.0*profit/NULLIF(revenue,0),2) profit_margin_pct,
       DENSE_RANK() OVER(ORDER BY revenue DESC) revenue_rank
FROM category ORDER BY revenue_rank;

-- 4. Regional sales and profitability
SELECT region, ROUND(SUM(sales),2) revenue, ROUND(SUM(profit),2) profit,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(sales),0),2) profit_margin_pct,
       COUNT(DISTINCT order_id) orders
FROM retail_sales GROUP BY region ORDER BY revenue DESC;

-- 5. Sales channel comparison
SELECT sales_channel, COUNT(DISTINCT order_id) orders, ROUND(SUM(sales),2) revenue,
       ROUND(SUM(profit),2) profit, ROUND(AVG(sales),2) avg_line_value
FROM retail_sales GROUP BY sales_channel ORDER BY revenue DESC;

-- 6. Top 10 products by revenue
SELECT product_name, category, SUM(quantity) units, ROUND(SUM(sales),2) revenue,
       ROUND(SUM(profit),2) profit
FROM retail_sales GROUP BY product_name, category ORDER BY revenue DESC LIMIT 10;

-- 7. Customer lifetime value proxy and repeat purchase behaviour
WITH customer_value AS (
 SELECT customer_id, COUNT(DISTINCT order_id) orders, SUM(sales) total_spend,
        SUM(profit) total_profit, MAX(order_date) last_purchase
 FROM retail_sales GROUP BY customer_id
)
SELECT customer_id, orders, ROUND(total_spend,2) total_spend,
       ROUND(total_profit,2) total_profit, last_purchase
FROM customer_value ORDER BY total_spend DESC LIMIT 20;

-- 8. Repeat customer rate
WITH c AS (SELECT customer_id, COUNT(DISTINCT order_id) orders FROM retail_sales GROUP BY customer_id)
SELECT COUNT(*) customers, SUM(CASE WHEN orders>1 THEN 1 ELSE 0 END) repeat_customers,
       ROUND(100.0*SUM(CASE WHEN orders>1 THEN 1 ELSE 0 END)/COUNT(*),2) repeat_customer_rate_pct
FROM c;

-- 9. Product profitability: lowest margin first
SELECT product_name, category, ROUND(SUM(sales),2) revenue, ROUND(SUM(profit),2) profit,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(sales),0),2) margin_pct
FROM retail_sales GROUP BY product_name, category ORDER BY margin_pct ASC;

-- 10. RFM-style customer metrics
SELECT customer_id,
       CAST(julianday((SELECT MAX(order_date) FROM retail_sales))-julianday(MAX(order_date)) AS INTEGER) recency_days,
       COUNT(DISTINCT order_id) frequency, ROUND(SUM(sales),2) monetary
FROM retail_sales GROUP BY customer_id ORDER BY monetary DESC;
