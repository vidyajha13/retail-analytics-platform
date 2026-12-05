WITH dates AS (
    SELECT DISTINCT DATE(order_purchase_timestamp) AS date_day
    FROM {{ ref('stg_orders') }}
    WHERE order_purchase_timestamp IS NOT NULL
)
SELECT
    date_day,
    EXTRACT(YEAR FROM date_day)::INT AS year,
    EXTRACT(MONTH FROM date_day)::INT AS month,
    TO_CHAR(date_day, 'Month') AS month_name,
    EXTRACT(QUARTER FROM date_day)::INT AS quarter,
    EXTRACT(WEEK FROM date_day)::INT AS week_of_year,
    EXTRACT(DOW FROM date_day)::INT AS day_of_week,
    CASE WHEN EXTRACT(DOW FROM date_day) IN (0, 6) THEN TRUE ELSE FALSE END AS is_weekend
FROM dates
