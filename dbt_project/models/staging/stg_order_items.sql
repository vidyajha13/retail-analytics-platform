SELECT
    order_id,
    order_item_id,
    product_id,
    seller_id,
    CAST(shipping_limit_date AS TIMESTAMP) AS shipping_limit_date,
    CAST(price AS NUMERIC(10, 2)) AS price,
    CAST(freight_value AS NUMERIC(10, 2)) AS freight_value,
    CAST(price + freight_value AS NUMERIC(10, 2)) AS total_item_value
FROM {{ source('raw_olist', 'olist_order_items_dataset') }}
WHERE order_id IS NOT NULL
