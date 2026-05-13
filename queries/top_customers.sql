SELECT 
    customer_id,
    COUNT(*) as order_count,
    ROUND(SUM(total_amount), 2) as total_spent,
    ROUND(AVG(total_amount), 2) as avg_order_value
FROM sales_orders
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 10
