# Power BI Executive Dashboard Build Guide (Olist_Retail_Dashboard.pbix)

## 1. Connect PostgreSQL to Power BI Desktop
1. Open **Power BI Desktop** -> **Get Data** -> **PostgreSQL database**.
2. Server: localhost | Database: etail_db.
3. Select tables from nalytics schema:
   - ct_orders
   - ct_order_items
   - dim_customers
   - dim_products
   - dim_date
4. Click **Load** (Import mode).

## 2. Star Schema Relationships (Model View)
- dim_customers[customer_unique_id] (1) -> ct_orders[customer_unique_id] (*)
- dim_date[date_day] (1) -> ct_orders[order_date] (*)
- dim_products[product_id] (1) -> ct_order_items[product_id] (*)
- ct_orders[order_id] (1) -> ct_order_items[order_id] (*)

## 3. Core DAX Measures (Create a _Measures Table)
`dax
Total Revenue = CALCULATE(SUM(fct_orders[total_order_value]), fct_orders[order_status] = "delivered")

Total Delivered Orders = CALCULATE(DISTINCTCOUNT(fct_orders[order_id]), fct_orders[order_status] = "delivered")

Average Order Value = DIVIDE([Total Revenue], [Total Delivered Orders], 0)

On Time Orders = CALCULATE(DISTINCTCOUNT(fct_orders[order_id]), fct_orders[order_status] = "delivered", fct_orders[delivery_delay_days] <= 0)

OTD % = DIVIDE([On Time Orders], [Total Delivered Orders], 0)

Avg Review Score = AVERAGE(fct_orders[avg_review_score])

Freight Ratio % = DIVIDE(SUM(fct_orders[total_freight]), SUM(fct_orders[order_subtotal]), 0)
# 1. Install dependencies
pip install -r requirements.txt

# 2. Load & validate raw data into PostgreSQL
python ingestion/load_data.py
python ingestion/data_quality_audit.py

# 3. Build dbt Star Schema & run tests
cd dbt_project && dbt run && dbt test && cd ..

# 4. Run Statistical EDA, Demand Forecasting & Churn Pipelines
python models/statistical_eda.py
python models/demand_forecasting.py
python models/customer_analytics.py

# 5. Launch Streamlit Dashboard
streamlit run app/streamlit_app.py
@"
# Power BI Executive Dashboard Build Guide (Olist_Retail_Dashboard.pbix)

## 1. Connect PostgreSQL to Power BI Desktop
1. Open Power BI Desktop -> Get Data -> PostgreSQL database.
2. Server: localhost | Database: retail_db.
3. Load tables from analytics schema: fct_orders, fct_order_items, dim_customers, dim_products, dim_date.

## 2. Star Schema Relationships
- dim_customers[customer_unique_id] (1) -> fct_orders[customer_unique_id] (*)
- dim_date[date_day] (1) -> fct_orders[order_date] (*)
- dim_products[product_id] (1) -> fct_order_items[product_id] (*)
- fct_orders[order_id] (1) -> fct_order_items[order_id] (*)

## 3. Core DAX Measures
- Total Revenue = CALCULATE(SUM(fct_orders[total_order_value]), fct_orders[order_status] = "delivered")
- Total Delivered Orders = CALCULATE(DISTINCTCOUNT(fct_orders[order_id]), fct_orders[order_status] = "delivered")
- Average Order Value = DIVIDE([Total Revenue], [Total Delivered Orders], 0)
- On Time Orders = CALCULATE(DISTINCTCOUNT(fct_orders[order_id]), fct_orders[order_status] = "delivered", fct_orders[delivery_delay_days] <= 0)
- OTD % = DIVIDE([On Time Orders], [Total Delivered Orders], 0)
- Avg Review Score = AVERAGE(fct_orders[avg_review_score])
- Freight Ratio % = DIVIDE(SUM(fct_orders[total_freight]), SUM(fct_orders[order_subtotal]), 0)

## 4. 3-Page Report Layout
- Page 1 (Executive Overview): 4 KPI Cards, Monthly Revenue Line Chart, Top 10 Categories Bar Chart, Year/State Slicers.
- Page 2 (Logistics & SLA): Brazil State Filled Map (OTD %), Scatter Plot (Delivery Delay vs Review Score), SLA Breach Table.
- Page 3 (Category Drill-Through): Drill-through on dim_products[category_name] showing Revenue, Freight Ratio %, and Order Trend.
