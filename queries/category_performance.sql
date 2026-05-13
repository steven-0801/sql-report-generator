SELECT 
    category,
    ROUND(SUM(total_amount), 2) as total_sales,
    COUNT(*) as order_count,
    ROUND(AVG(profit_margin), 2) as avg_margin,
    ROUND(100.0 * SUM(profit_margin) / SUM(total_amount), 2) as margin_rate
FROM sales_orders
GROUP BY category
ORDER BY total_sales DESC
