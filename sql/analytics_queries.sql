-- 1. MONTHLY REVENUE & RUNNING TOTALS
WITH monthly_sales AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS sales_month,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_unique_id) AS active_customers,
        SUM(total_order_value) AS monthly_revenue
    FROM analytics.fct_orders
    WHERE order_status = 'delivered'
    GROUP BY 1
)
SELECT
    sales_month,
    total_orders,
    active_customers,
    monthly_revenue,
    SUM(monthly_revenue) OVER (ORDER BY sales_month) AS cumulative_revenue,
    LAG(monthly_revenue) OVER (ORDER BY sales_month) AS prev_month_revenue,
    ROUND(
        ((monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY sales_month))
        / NULLIF(LAG(monthly_revenue) OVER (ORDER BY sales_month), 0)) * 100, 2
    ) AS mom_growth_pct
FROM monthly_sales
ORDER BY sales_month;

-- 2. COHORT RETENTION ANALYSIS
WITH customer_cohorts AS (
    SELECT
        customer_unique_id,
        DATE_TRUNC('month', MIN(order_date))::DATE AS cohort_month
    FROM analytics.fct_orders
    WHERE order_status = 'delivered'
    GROUP BY 1
),
order_activities AS (
    SELECT
        o.customer_unique_id,
        c.cohort_month,
        (EXTRACT(YEAR FROM o.order_date) - EXTRACT(YEAR FROM c.cohort_month)) * 12 +
        (EXTRACT(MONTH FROM o.order_date) - EXTRACT(MONTH FROM c.cohort_month)) AS month_number
    FROM analytics.fct_orders o
    JOIN customer_cohorts c ON o.customer_unique_id = c.customer_unique_id
    WHERE o.order_status = 'delivered'
)
SELECT
    cohort_month,
    COUNT(DISTINCT CASE WHEN month_number = 0 THEN customer_unique_id END) AS m0_users,
    COUNT(DISTINCT CASE WHEN month_number = 1 THEN customer_unique_id END) AS m1_users,
    COUNT(DISTINCT CASE WHEN month_number = 2 THEN customer_unique_id END) AS m2_users,
    COUNT(DISTINCT CASE WHEN month_number = 3 THEN customer_unique_id END) AS m3_users
FROM order_activities
GROUP BY cohort_month
ORDER BY cohort_month;

-- 3. RFM CUSTOMER SCORING
WITH max_date AS (
    SELECT MAX(order_date) AS ref_date FROM analytics.fct_orders
),
rfm_base AS (
    SELECT
        customer_unique_id,
        (SELECT ref_date FROM max_date) - MAX(order_date) AS recency_days,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(total_order_value) AS monetary
    FROM analytics.fct_orders
    WHERE order_status = 'delivered'
    GROUP BY customer_unique_id
)
SELECT
    customer_unique_id,
    recency_days,
    frequency,
    monetary,
    NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
    NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
    NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
FROM rfm_base;
