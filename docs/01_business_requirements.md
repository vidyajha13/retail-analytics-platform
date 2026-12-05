# 01. Business Requirements & Analytics Charter

## 1. Business Problem Statement
Olist (Brazilian E-Commerce Marketplace) is experiencing rapid GMV growth, but net profitability and long-term retention are under pressure due to:
1. Low customer repeat purchase rates.
2. Delivery SLA breaches in specific regions driving 1-star and 2-star reviews.
3. High freight-to-price ratios eroding margins in bulky/low-ticket categories.

## 2. Stakeholder Matrix
| Stakeholder | Primary Goal | Required Deliverable / Dashboard View |
| :--- | :--- | :--- |
| **VP of Operations** | Reduce late deliveries & seller bottlenecks | State-wise On-Time Delivery (OTD%) & Delay vs Review Score analysis |
| **Head of Marketing** | Improve repeat purchase & reduce churn | RFM Customer Segmentation (Champions vs At Risk) & Win-back target list |
| **Category & Finance Manager** | Optimize category margins & shipping costs | Category Revenue, Freight-to-Price Ratio, and Payment Installment trends |
| **Data Engineering Lead** | Ensure clean, reconciled, automated pipelines | Data Quality Audit Report, dbt Star Schema tests, and ETL workflow |

## 3. Core Business Questions
1. What is our monthly GMV trend, and which top 10 categories drive the majority of revenue?
2. How strongly do late deliveries impact customer review scores, and which states have the worst SLA delays?
3. What percentage of unique customers (customer_unique_id) make repeat purchases?
4. Which product categories have a freight-to-price ratio exceeding 30%?
5. How do credit card installment plans affect Average Order Value (AOV)?

## 4. Key Performance Indicators (KPIs)
- **GMV (Gross Merchandise Value):** Total delivered product sales (SUM(price)).
- **AOV (Average Order Value):** Total Revenue / Total Delivered Orders.
- **On-Time Delivery Rate (OTD %):** % of delivered orders where delivered_date <= estimated_date.
- **Repeat Customer Rate (%):** % of customer_unique_id with > 1 delivered order.
- **Freight Ratio (%):** SUM(freight_value) / SUM(price).

## 5. Data Granularity & Keys
- olist_orders_dataset: 1 row = 1 unique order (PK: order_id, FK: customer_id).
- olist_order_items_dataset: 1 row = 1 line item within an order (Composite PK: order_id + order_item_id, FK: product_id, seller_id).
- olist_customers_dataset: customer_id is per-order, whereas customer_unique_id identifies the actual person across repeat orders.
