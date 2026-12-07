-- Olist Brazilian E-Commerce - Analysis Queries
-- Business insights for portfolio and dashboard

-- 1. Customer Repeat Purchase Rate
WITH customer_orders AS (
    SELECT 
        customer_unique_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM vw_order_summary
    WHERE is_delivered = TRUE
    GROUP BY customer_unique_id
)
SELECT 
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (WHERE order_count = 1) AS one_time_customers,
    COUNT(*) FILTER (WHERE order_count > 1) AS repeat_customers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE order_count > 1) / COUNT(*), 2) AS repeat_purchase_rate_pct,
    ROUND(AVG(order_count), 2) AS avg_orders_per_customer
FROM customer_orders;

-- 2. Seller Revenue Concentration
WITH seller_revenue AS (
    SELECT 
        seller_id,
        SUM(total_revenue) AS revenue,
        SUM(SUM(total_revenue)) OVER () AS total_revenue,
        SUM(SUM(total_revenue)) OVER (ORDER BY SUM(total_revenue) DESC) AS cumulative_revenue
    FROM vw_seller_performance
    GROUP BY seller_id
)
SELECT 
    COUNT(*) AS total_sellers,
    COUNT(*) FILTER (WHERE cumulative_revenue / total_revenue <= 0.8) AS sellers_for_80pct_revenue,
    ROUND(100.0 * COUNT(*) FILTER (WHERE cumulative_revenue / total_revenue <= 0.8) / COUNT(*), 1) AS pct_sellers_for_80pct
FROM seller_revenue;

-- 3. Delivery Performance Impact on Satisfaction
SELECT 
    CASE 
        WHEN delivery_days <= 7 THEN '1-7 days'
        WHEN delivery_days <= 14 THEN '8-14 days'
        WHEN delivery_days <= 21 THEN '15-21 days'
        ELSE '22+ days'
    END AS delivery_bucket,
    COUNT(*) AS orders,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(AVG(total_order_value), 2) AS avg_order_value
FROM vw_order_summary
WHERE is_delivered = TRUE
  AND delivery_days IS NOT NULL
  AND review_score IS NOT NULL
GROUP BY 1
ORDER BY MIN(delivery_days);
