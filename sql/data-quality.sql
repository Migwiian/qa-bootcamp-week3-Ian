SELECT o.*
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.id
WHERE c.id IS NULL;

SELECT 
    LOWER(TRIM(email)) AS normalized_email,
    COUNT(*) AS occurrence_count
FROM customers
WHERE email IS NOT NULL
GROUP BY LOWER(TRIM(email))
HAVING COUNT(*) > 1;

SELECT *
FROM order_items
WHERE quantity < 1
   OR quantity IS NULL;

SELECT * 
FROM products
WHERE stock < 0
OR stock IS NULL;


SELECT o.*
FROM orders o
LEFT JOIN order_items oi ON o.id = oi.order_id
WHERE oi.id IS NULL;

-- Check: Order total matches sum of line items
SELECT
    o.id AS order_id,
    o.total AS order_total,
    SUM(oi.quantity * oi.unit_price) AS items_total
FROM orders o
JOIN order_items oi ON o.id = oi.order_id
GROUP BY o.id, o.total
HAVING ABS(o.total - SUM(oi.quantity * oi.unit_price)) > 0.01