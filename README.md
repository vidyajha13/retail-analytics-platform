# End-to-End Retail Analytics & Machine Learning Platform (Olist E-Commerce)

An industry-grade **Data Analytics, Business Intelligence, Data Engineering, and Machine Learning** platform built on the Olist Brazilian E-Commerce dataset (~100K orders across 9 relational tables).

## Architecture & Tech Stack
- **Database & Warehousing:** PostgreSQL 18 (raw & analytics schemas), **dbt** Star Schema (fct_orders, fct_order_items, dim_customers, dim_products, dim_date) with automated schema tests.
- **Data Engineering & Orchestration:** Python ETL ingestion & validation (ingestion/), **Apache Airflow** DAG (orchestration/airflow_olist_dag.py), and **PySpark** distributed ETL job (orchestration/pyspark_etl_job.py).
- **Statistical & ML Modeling:** SciPy Hypothesis Testing, **LightGBM** Demand Forecasting + Inventory Safety Stock/Reorder Points, **K-Means** RFM Segmentation, and **Random Forest** Churn Prediction tracked via **MLflow**.
- **BI & Executive Reporting:** Interactive **Streamlit** Web App (app/streamlit_app.py), **Power BI** Dashboard Blueprint (dashboard/), Dynamic **Excel** Executive Workbook (excel/Olist_Executive_Analysis.xlsx), and **PowerPoint** Client Presentation (docs/Olist_Executive_Presentation.pptx).

## Key Business Insights Discovered
1. **Logistics SLA Impact (Welch's t-test, p < 0.0001):** Late deliveries drop average customer satisfaction by **2.02 stars** (4.29 on-time vs. 2.27 late), with a correlation of r = -0.2616.
2. **Inventory Optimization:** Calculated 95% service-level Safety Stock and Reorder Points across top categories (Health & Beauty: 224 units, Bed Bath Table: 170 units).
3. **Customer Retention (RFM Clustering):** Segmented 93,358 unique buyers into 4 tiers, isolating 2,419 Champions (avg spend R$ 1,160.61) and high-risk retention targets.

## Repository Structure
- app/ : Interactive 4-tab Streamlit Executive & ML App
- dashboard/ : Power BI Star Schema, DAX & Drill-through Guide
- data/ : Raw & processed ML/forecasting datasets
- dbt_project/ : dbt staging views, marts star schema & data tests
- docs/ : Business Requirements, Data Quality Audit, Stats Report & PPTX
- excel/ : Automated Excel Executive Workbook with live formulas & charts
- ingestion/ : Python data loaders, validators, audit & report generators
- models/ : LightGBM forecasting, K-Means RFM, Random Forest churn & SciPy EDA
- orchestration/ : Apache Airflow DAG & PySpark ETL script
- sql/ : Advanced SQL queries (Window functions, Cohort retention, RFM)
