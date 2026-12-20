-- Olist Retail Sales & Customer Insights: Analytical SQL Queries
-- Compatible with PostgreSQL / DuckDB / SQLite (adjust date/interval syntax if needed)

-- 1. Executive KPIs (Jan 2017 - Aug 2018)
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    ROUND(SUM(total_item_value), 2) AS total_gmv,
    ROUND(SUM(total_item_value) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS aov,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(AVG(is_late_delivery) * 100, 2) AS late_delivery_pct
FROM olist_retail_cleaned_master
WHERE purchase_year_month BETWEEN '2017-01' AND '2018-08';

-- 2. Monthly GMV & Order Trend
SELECT
    purchase_year_month,
    COUNT(DISTINCT order_id) AS orders_count,
    ROUND(SUM(price), 2) AS items_revenue,
    ROUND(SUM(freight_value), 2) AS freight_revenue,
    ROUND(SUM(total_item_value), 2) AS gmv
FROM olist_retail_cleaned_master
WHERE purchase_year_month BETWEEN '2017-01' AND '2018-08'
GROUP BY purchase_year_month
ORDER BY purchase_year_month;

-- 3. Top Product Categories by Revenue
SELECT
    category_english,
    COUNT(DISTINCT order_id) AS orders_count,
    ROUND(SUM(price), 2) AS item_sales,
    ROUND(AVG(review_score), 2) AS avg_review_score
FROM olist_retail_cleaned_master
GROUP BY category_english
ORDER BY item_sales DESC
LIMIT 10;

-- 4. Geographic Concentration by Customer State
SELECT
    customer_state,
    COUNT(DISTINCT order_id) AS orders_count,
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    ROUND(SUM(total_item_value), 2) AS gmv
FROM olist_retail_cleaned_master
GROUP BY customer_state
ORDER BY orders_count DESC
LIMIT 10;

-- 5. Fulfillment SLA Impact on Customer Review Scores
SELECT
    CASE
        WHEN is_late_delivery = 1 THEN 'Late Delivery'
        WHEN is_late_delivery = 0 THEN 'On-Time Delivery'
        ELSE 'Unknown / Not Delivered'
    END AS sla_status,
    COUNT(DISTINCT order_id) AS orders_count,
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
    ROUND(AVG(review_score), 2) AS avg_review_score
FROM olist_retail_cleaned_master
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY orders_count DESC;
