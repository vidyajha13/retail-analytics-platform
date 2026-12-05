SELECT
    customer_unique_id,
    MIN(customer_city) AS customer_city,
    MIN(customer_state) AS customer_state,
    MIN(customer_zip_code_prefix) AS customer_zip_code_prefix,
    COUNT(DISTINCT customer_id) AS total_customer_accounts
FROM {{ ref('stg_customers') }}
GROUP BY customer_unique_id
