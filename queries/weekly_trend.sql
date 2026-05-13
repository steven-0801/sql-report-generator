SELECT 
    strftime('%W', order_date) as week_number,
    strftime('%Y', order_date) as year,
    ROUND(SUM(total_amount), 2) as total_sales,
    COUNT(*) as order_count
FROM sales_orders
WHERE order_date IS NOT NULL
GROUP BY year, week_number
ORDER BY year, week_number
LIMIT 12
