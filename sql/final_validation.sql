USE ecommerce_analytics;

-- 1. Total orders
SELECT COUNT(*) AS total_orders
FROM orders;

-- 2. Delivered orders
SELECT COUNT(*) AS delivered_orders
FROM orders
WHERE order_status = 'delivered';

-- 3. Total revenue
SELECT ROUND(SUM(i.price), 2) AS total_revenue
FROM order_items i
JOIN orders o
    ON i.order_id = o.order_id
WHERE o.order_status = 'delivered';

-- 4. Unique customers
SELECT COUNT(DISTINCT customer_unique_id)
    AS unique_customers
FROM customers;

-- 5. Delivery completion rate
SELECT ROUND(
    100.0 * SUM(
        CASE WHEN order_status = 'delivered'
        THEN 1 ELSE 0 END
    ) / COUNT(*), 2
) AS delivery_completion_rate
FROM orders;

-- 6. Canceled orders
SELECT COUNT(*) AS canceled_orders
FROM orders
WHERE order_status = 'canceled';

-- 7. Average review score
SELECT ROUND(AVG(review_score), 2)
    AS average_review_score
FROM order_reviews;

-- 8. Average delivery days
SELECT ROUND(AVG(
    DATEDIFF(
        order_delivered_customer_date,
        order_purchase_timestamp
    )
), 2) AS average_delivery_days
FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL
AND order_purchase_timestamp IS NOT NULL;

-- 9. On-time delivery rate
SELECT ROUND(
    100.0 * SUM(
        CASE
            WHEN order_delivered_customer_date
                <= order_estimated_delivery_date
            THEN 1 ELSE 0
        END
    ) / COUNT(*), 2
) AS on_time_delivery_rate
FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL
AND order_estimated_delivery_date IS NOT NULL;

-- 10. Total payments
SELECT ROUND(SUM(payment_value), 2)
    AS total_payments
FROM order_payments;
USE ecommerce_analytics;

-- 11. Total Units Sold
SELECT COUNT(*) AS total_units_sold
FROM order_items i
JOIN orders o
    ON i.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- 12. Total Freight
SELECT ROUND(SUM(freight_value), 2)
    AS total_freight
FROM order_items;


-- 13. Average Order Value
SELECT ROUND(
    SUM(i.price) / COUNT(DISTINCT o.order_id),
    2
) AS average_order_value
FROM order_items i
JOIN orders o
    ON i.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- 14 to 17. Customer Retention Validation
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    COUNT(*) AS delivered_customers,

    SUM(CASE WHEN order_count = 1
        THEN 1 ELSE 0 END)
        AS one_time_customers,

    SUM(CASE WHEN order_count > 1
        THEN 1 ELSE 0 END)
        AS repeat_customers,

    ROUND(
        100.0 * SUM(
            CASE WHEN order_count > 1
            THEN 1 ELSE 0 END
        ) / COUNT(*), 2
    ) AS repeat_customer_rate

FROM customer_orders;