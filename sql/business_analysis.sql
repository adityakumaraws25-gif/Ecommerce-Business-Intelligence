USE ecommerce_analytics;

SELECT
    ROUND(SUM(i.price), 2) AS total_revenue
FROM order_items i
JOIN orders o ON i.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- Query 2: Total Orders and Delivered Orders

SELECT
    COUNT(*) AS total_orders,
    SUM(CASE
        WHEN order_status = 'delivered'
        THEN 1 ELSE 0
    END) AS delivered_orders
FROM orders;


-- Query 3: Total Unique Customers

SELECT
    COUNT(DISTINCT customer_unique_id)
    AS total_unique_customers
FROM customers;



-- Query 4: Average Order Value (AOV)

SELECT
    ROUND(
        SUM(i.price) /
        NULLIF(COUNT(DISTINCT i.order_id), 0),
        2
    ) AS average_order_value
FROM order_items i
JOIN orders o
    ON i.order_id = o.order_id
WHERE o.order_status = 'delivered';



-- Query 5: Monthly Revenue Trends

SELECT
    DATE_FORMAT(
        o.order_purchase_timestamp, '%Y-%m'
    ) AS sales_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(i.price), 2) AS monthly_revenue
FROM orders o
JOIN order_items i
    ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY sales_month
ORDER BY sales_month;



-- Query 6: Top 10 Product Categories by Revenue

SELECT
    COALESCE(
        t.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS product_category,
    COUNT(i.order_item_id) AS units_sold,
    ROUND(SUM(i.price), 2) AS total_revenue
FROM order_items i
JOIN orders o
    ON i.order_id = o.order_id
JOIN products p
    ON i.product_id = p.product_id
LEFT JOIN category_translation t
    ON p.product_category_name =
       t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY product_category
ORDER BY total_revenue DESC
LIMIT 10;



-- Query 7: Top 10 States by Revenue

SELECT
    c.customer_state AS state,
    COUNT(DISTINCT c.customer_unique_id)
        AS unique_customers,
    COUNT(DISTINCT o.order_id)
        AS total_orders,
    ROUND(SUM(i.price), 2)
        AS total_revenue
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items i
    ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_revenue DESC
LIMIT 10;



-- Query 8: Top 10 Performing Sellers

SELECT
    s.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(i.order_item_id) AS units_sold,
    ROUND(SUM(i.price), 2) AS total_revenue
FROM sellers s
JOIN order_items i
    ON s.seller_id = i.seller_id
JOIN orders o
    ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY
    s.seller_id,
    s.seller_city,
    s.seller_state
ORDER BY total_revenue DESC
LIMIT 10;



-- Query 9: Payment Method Analysis

SELECT
    payment_type,
    COUNT(*) AS payment_transactions,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(payment_value), 2) AS total_payment,
    ROUND(AVG(payment_value), 2) AS average_payment
FROM order_payments
GROUP BY payment_type
ORDER BY total_payment DESC;



-- Query 10: Order Status Analysis

SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM orders),
        2
    ) AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;



-- Query 11: Repeat Customer Rate

WITH customer_frequency AS (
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
    COUNT(*) AS total_customers,

    SUM(CASE
        WHEN order_count = 1 THEN 1
        ELSE 0
    END) AS one_time_customers,

    SUM(CASE
        WHEN order_count > 1 THEN 1
        ELSE 0
    END) AS repeat_customers,

    ROUND(
        SUM(CASE
            WHEN order_count > 1 THEN 1
            ELSE 0
        END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_rate

FROM customer_frequency;



-- Query 12: Top 10 Customers by Spending

SELECT
    c.customer_unique_id,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(i.order_item_id) AS total_items,
    ROUND(SUM(i.price), 2) AS total_spending,
    ROUND(
        SUM(i.price) /
        NULLIF(COUNT(DISTINCT o.order_id), 0),
        2
    ) AS average_order_value
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items i
    ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id
ORDER BY total_spending DESC
LIMIT 10;



-- Query 13: Average Delivery Time

SELECT
    COUNT(*) AS analyzed_orders,

    ROUND(
        AVG(
            TIMESTAMPDIFF(
                HOUR,
                order_purchase_timestamp,
                order_delivered_customer_date
            ) / 24.0
        ),
        2
    ) AS average_delivery_days,

    MIN(
        DATEDIFF(
            order_delivered_customer_date,
            order_purchase_timestamp
        )
    ) AS minimum_delivery_days,

    MAX(
        DATEDIFF(
            order_delivered_customer_date,
            order_purchase_timestamp
        )
    ) AS maximum_delivery_days

FROM orders

WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL
AND order_purchase_timestamp IS NOT NULL
AND order_delivered_customer_date >=
    order_purchase_timestamp;



-- Query 14: On-Time Delivery Rate

SELECT
    COUNT(*) AS analyzed_orders,

    SUM(CASE
        WHEN DATE(order_delivered_customer_date)
            <= DATE(order_estimated_delivery_date)
        THEN 1 ELSE 0
    END) AS on_time_orders,

    SUM(CASE
        WHEN DATE(order_delivered_customer_date)
            > DATE(order_estimated_delivery_date)
        THEN 1 ELSE 0
    END) AS late_orders,

    ROUND(
        SUM(CASE
            WHEN DATE(order_delivered_customer_date)
                <= DATE(order_estimated_delivery_date)
            THEN 1 ELSE 0
        END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_delivery_rate

FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date IS NOT NULL
AND order_estimated_delivery_date IS NOT NULL
AND order_purchase_timestamp IS NOT NULL
AND order_delivered_customer_date >=
    order_purchase_timestamp;



-- Query 15: Customer Satisfaction Analysis

SELECT
    review_score,
    COUNT(*) AS total_reviews,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM order_reviews
         WHERE review_score BETWEEN 1 AND 5),
        2
    ) AS percentage
FROM order_reviews
WHERE review_score BETWEEN 1 AND 5
GROUP BY review_score
ORDER BY review_score DESC;

-- Overall Average Review Score

SELECT
    COUNT(*) AS total_reviews,
    ROUND(AVG(review_score), 2)
        AS average_review_score,
    ROUND(
        SUM(CASE
            WHEN review_score >= 4 THEN 1
            ELSE 0
        END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS positive_review_rate
FROM order_reviews
WHERE review_score BETWEEN 1 AND 5;



USE ecommerce_analytics;

-- ==========================================
-- QUERY 15: CUSTOMER SATISFACTION ANALYSIS
-- ==========================================

SELECT
    review_score,
    COUNT(*) AS total_reviews,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*)
         FROM order_reviews
         WHERE review_score BETWEEN 1 AND 5),
        2
    ) AS percentage
FROM order_reviews
WHERE review_score BETWEEN 1 AND 5
GROUP BY review_score
ORDER BY review_score DESC;

-- Overall customer satisfaction

SELECT
    COUNT(*) AS total_reviews,
    ROUND(AVG(review_score), 2)
        AS average_review_score,
    ROUND(
        SUM(CASE
            WHEN review_score >= 4 THEN 1
            ELSE 0
        END) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS positive_review_rate
FROM order_reviews
WHERE review_score BETWEEN 1 AND 5;


-- ==========================================
-- QUERY 16: MONTH-OVER-MONTH REVENUE GROWTH
-- ==========================================

WITH RECURSIVE months AS (
    SELECT CAST(
        DATE_FORMAT(
            MIN(order_purchase_timestamp),
            '%Y-%m-01'
        ) AS DATE
    ) AS sales_month
    FROM orders
    WHERE order_status = 'delivered'

    UNION ALL

    SELECT DATE_ADD(sales_month, INTERVAL 1 MONTH)
    FROM months
    WHERE sales_month < (
        SELECT CAST(
            DATE_FORMAT(
                MAX(order_purchase_timestamp),
                '%Y-%m-01'
            ) AS DATE
        )
        FROM orders
        WHERE order_status = 'delivered'
    )
),

monthly_revenue AS (
    SELECT
        CAST(DATE_FORMAT(
            o.order_purchase_timestamp, '%Y-%m-01'
        ) AS DATE) AS sales_month,
        SUM(i.price) AS revenue
    FROM orders o
    JOIN order_items i
        ON o.order_id = i.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY sales_month
),

revenue_comparison AS (
    SELECT
        m.sales_month,
        COALESCE(r.revenue, 0) AS revenue,
        LAG(COALESCE(r.revenue, 0)) OVER (
            ORDER BY m.sales_month
        ) AS previous_month_revenue
    FROM months m
    LEFT JOIN monthly_revenue r
        ON m.sales_month = r.sales_month
)

SELECT
    sales_month,
    ROUND(revenue, 2) AS current_revenue,
    ROUND(previous_month_revenue, 2)
        AS previous_month_revenue,
    ROUND(
        (revenue - previous_month_revenue)
        * 100.0 /
        NULLIF(previous_month_revenue, 0),
        2
    ) AS growth_percentage
FROM revenue_comparison
ORDER BY sales_month;


-- ==========================================
-- QUERY 17: CUMULATIVE REVENUE ANALYSIS
-- ==========================================

WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(
            o.order_purchase_timestamp, '%Y-%m'
        ) AS sales_month,
        SUM(i.price) AS monthly_revenue
    FROM orders o
    JOIN order_items i
        ON o.order_id = i.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY sales_month
)

SELECT
    sales_month,
    ROUND(monthly_revenue, 2)
        AS monthly_revenue,
    ROUND(
        SUM(monthly_revenue) OVER (
            ORDER BY sales_month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ),
        2
    ) AS cumulative_revenue
FROM monthly_sales
ORDER BY sales_month;


-- ==========================================
-- QUERY 18: PRODUCT RANKING WITHIN CATEGORY
-- ==========================================

WITH product_sales AS (
    SELECT
        p.product_id,
        COALESCE(
            t.product_category_name_english,
            p.product_category_name,
            'Unknown'
        ) AS category,
        COUNT(i.order_item_id) AS units_sold,
        SUM(i.price) AS revenue
    FROM products p
    JOIN order_items i
        ON p.product_id = i.product_id
    JOIN orders o
        ON i.order_id = o.order_id
    LEFT JOIN category_translation t
        ON p.product_category_name =
           t.product_category_name
    WHERE o.order_status = 'delivered'
    GROUP BY p.product_id, category
),

ranked_products AS (
    SELECT
        product_id,
        category,
        units_sold,
        revenue,
        DENSE_RANK() OVER (
            PARTITION BY category
            ORDER BY revenue DESC
        ) AS product_rank
    FROM product_sales
)

SELECT
    category,
    product_id,
    units_sold,
    ROUND(revenue, 2) AS total_revenue,
    product_rank
FROM ranked_products
WHERE product_rank <= 3
ORDER BY category, product_rank, product_id;


-- ==========================================
-- QUERY 19: CUSTOMER COHORT RETENTION
-- ==========================================

WITH customer_activity AS (
    SELECT DISTINCT
        c.customer_unique_id,
        CAST(
            DATE_FORMAT(
                o.order_purchase_timestamp,
                '%Y-%m-01'
            ) AS DATE
        ) AS order_month
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    AND o.order_purchase_timestamp IS NOT NULL
    AND c.customer_unique_id IS NOT NULL
),

first_purchase AS (
    SELECT
        customer_unique_id,
        MIN(order_month) AS cohort_month
    FROM customer_activity
    GROUP BY customer_unique_id
),

cohort_activity AS (
    SELECT
        a.customer_unique_id,
        f.cohort_month,
        TIMESTAMPDIFF(
            MONTH,
            f.cohort_month,
            a.order_month
        ) AS month_number
    FROM customer_activity a
    JOIN first_purchase f
        ON a.customer_unique_id =
           f.customer_unique_id
),

cohort_size AS (
    SELECT
        cohort_month,
        COUNT(*) AS total_customers
    FROM first_purchase
    GROUP BY cohort_month
)

SELECT
    ca.cohort_month,
    ca.month_number,
    cs.total_customers AS cohort_size,
    COUNT(DISTINCT ca.customer_unique_id)
        AS active_customers,
    ROUND(
        COUNT(DISTINCT ca.customer_unique_id)
        * 100.0 /
        NULLIF(cs.total_customers, 0),
        2
    ) AS retention_rate
FROM cohort_activity ca
JOIN cohort_size cs
    ON ca.cohort_month = cs.cohort_month
GROUP BY
    ca.cohort_month,
    ca.month_number,
    cs.total_customers
ORDER BY
    ca.cohort_month,
    ca.month_number;


-- ==========================================
-- QUERY 20: RFM CUSTOMER SEGMENTATION
-- ==========================================
-- R = Recency
-- F = Frequency
-- M = Monetary Value

CREATE OR REPLACE VIEW customer_rfm AS

WITH reference_date AS (
    SELECT
        DATE_ADD(
            DATE(MAX(order_purchase_timestamp)),
            INTERVAL 1 DAY
        ) AS analysis_date
    FROM orders
    WHERE order_status = 'delivered'
),

rfm_data AS (
    SELECT
        c.customer_unique_id,

        DATEDIFF(
            r.analysis_date,
            MAX(o.order_purchase_timestamp)
        ) AS recency,

        COUNT(DISTINCT o.order_id)
            AS frequency,

        ROUND(SUM(i.price), 2)
            AS monetary

    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    JOIN order_items i
        ON o.order_id = i.order_id
    CROSS JOIN reference_date r

    WHERE o.order_status = 'delivered'
    AND c.customer_unique_id IS NOT NULL
    AND o.order_purchase_timestamp IS NOT NULL

    GROUP BY
        c.customer_unique_id,
        r.analysis_date
),

rfm_scores AS (
    SELECT
        customer_unique_id,
        recency,
        frequency,
        monetary,

        NTILE(5) OVER (
            ORDER BY recency DESC,
            customer_unique_id
        ) AS r_score,

        CASE
            WHEN frequency >= 5 THEN 5
            WHEN frequency = 4 THEN 4
            WHEN frequency = 3 THEN 3
            WHEN frequency = 2 THEN 2
            ELSE 1
        END AS f_score,

        NTILE(5) OVER (
            ORDER BY monetary ASC,
            customer_unique_id
        ) AS m_score

    FROM rfm_data
),

customer_segments AS (
    SELECT
        *,
        CONCAT(r_score, f_score, m_score)
            AS rfm_score,

        CASE
            WHEN r_score >= 4
                 AND f_score >= 3
                 AND m_score >= 4
                THEN 'Champions'

            WHEN f_score >= 3
                 AND r_score >= 3
                THEN 'Loyal Customers'

            WHEN r_score >= 4
                 AND frequency = 1
                THEN 'New Customers'

            WHEN r_score >= 3
                 AND frequency >= 2
                THEN 'Potential Loyalists'

            WHEN r_score <= 2
                 AND frequency >= 2
                THEN 'At Risk'

            WHEN r_score = 1
                 AND frequency = 1
                THEN 'Lost Customers'

            ELSE 'Need Attention'

        END AS customer_segment

    FROM rfm_scores
)

SELECT *
FROM customer_segments;


-- View individual customer segments

SELECT *
FROM customer_rfm
ORDER BY monetary DESC
LIMIT 100;


-- RFM SEGMENT SUMMARY

SELECT
    customer_segment,
    COUNT(*) AS total_customers,
    ROUND(AVG(recency), 2)
        AS average_recency,
    ROUND(AVG(frequency), 2)
        AS average_frequency,
    ROUND(AVG(monetary), 2)
        AS average_customer_spending,
    ROUND(SUM(monetary), 2)
        AS total_revenue
FROM customer_rfm
GROUP BY customer_segment
ORDER BY total_revenue DESC;
