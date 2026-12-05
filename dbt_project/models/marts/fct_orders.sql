WITH order_totals AS (
    SELECT
        order_id,
        COUNT(order_item_id) AS item_count,
        SUM(price) AS order_subtotal,
        SUM(freight_value) AS total_freight,
        SUM(total_item_value) AS total_order_value
    FROM {{ ref('stg_order_items') }}
    GROUP BY order_id
),
reviews AS (
    SELECT
        order_id,
        AVG(review_score)::NUMERIC(3, 2) AS avg_review_score
    FROM {{ source('raw_olist', 'olist_order_reviews_dataset') }}
    GROUP BY order_id
)
SELECT
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    o.order_status,
    o.order_purchase_timestamp,
    DATE(o.order_purchase_timestamp) AS order_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    EXTRACT(DAY FROM (o.order_delivered_customer_date - o.order_purchase_timestamp)) AS actual_delivery_days,
    EXTRACT(DAY FROM (o.order_delivered_customer_date - o.order_estimated_delivery_date)) AS delivery_delay_days,
    COALESCE(ot.item_count, 0) AS item_count,
    COALESCE(ot.order_subtotal, 0) AS order_subtotal,
    COALESCE(ot.total_freight, 0) AS total_freight,
    COALESCE(ot.total_order_value, 0) AS total_order_value,
    r.avg_review_score
FROM {{ ref('stg_orders') }} o
LEFT JOIN {{ ref('stg_customers') }} c ON o.customer_id = c.customer_id
LEFT JOIN order_totals ot ON o.order_id = ot.order_id
LEFT JOIN reviews r ON o.order_id = r.order_id
