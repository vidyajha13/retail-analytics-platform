from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "jigyasa_jha",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="olist_end_to_end_retail_pipeline",
    default_args=default_args,
    description="Automated ELT & ML Pipeline: Raw CSV -> PostgreSQL -> dbt -> LightGBM/Churn",
    schedule_interval="0 2 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["retail", "elt", "dbt", "ml"],
) as dag:

    ingest_raw_data = BashOperator(
        task_id="ingest_and_validate_csvs",
        bash_command="python /opt/airflow/project/ingestion/load_data.py",
    )

    run_data_audit = BashOperator(
        task_id="run_data_quality_audit",
        bash_command="python /opt/airflow/project/ingestion/data_quality_audit.py",
    )

    run_dbt_models = BashOperator(
        task_id="dbt_build_star_schema",
        bash_command="cd /opt/airflow/project/dbt_project && dbt run && dbt test",
    )

    train_forecast_model = BashOperator(
        task_id="run_demand_forecasting",
        bash_command="python /opt/airflow/project/models/demand_forecasting.py",
    )

    train_churn_model = BashOperator(
        task_id="run_customer_segmentation_churn",
        bash_command="python /opt/airflow/project/models/customer_analytics.py",
    )

    ingest_raw_data >> run_data_audit >> run_dbt_models >> [train_forecast_model, train_churn_model]
