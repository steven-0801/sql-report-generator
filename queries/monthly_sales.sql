SELECT 
    month,
    SUM(total_amount) as total_sales,
    COUNT(DISTINCT order_id) as order_count,
    ROUND(AVG(total_amount), 2) as avg_order_value,
    COUNT(DISTINCT customer_id) as unique_customers
FROM sales_orders
WHERE month IS NOT NULL
GROUP BY month
ORDER BY month
