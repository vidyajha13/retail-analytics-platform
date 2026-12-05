import os
import warnings
import numpy as np
import pandas as pd
import mlflow
import mlflow.sklearn
from sqlalchemy import create_engine, URL
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, classification_report
from dotenv import load_dotenv

warnings.filterwarnings("ignore")
load_dotenv()

db_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME", "retail_db"),
)

def build_customer_features():
    engine = create_engine(db_url)
    query = """
    WITH ref AS (
        SELECT MAX(order_date) AS max_date FROM analytics.fct_orders WHERE order_status = 'delivered'
    )
    SELECT
        o.customer_unique_id,
        c.customer_state,
        ((SELECT max_date FROM ref) - MAX(o.order_date)) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(o.total_order_value) AS monetary,
        AVG(o.total_order_value) AS avg_order_value,
        AVG(COALESCE(o.delivery_delay_days, 0)) AS avg_delay_days,
        AVG(COALESCE(o.avg_review_score, 4.0)) AS avg_review_score
    FROM analytics.fct_orders o
    LEFT JOIN analytics.dim_customers c ON o.customer_unique_id = c.customer_unique_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1, 2;
    """
    return pd.read_sql(query, engine)

def run_segmentation_and_churn():
    print("Fetching customer metrics from PostgreSQL...")
    df = build_customer_features()

    # 1. RFM K-Means Segmentation
    rfm_cols = ["recency_days", "frequency", "monetary"]
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(df[rfm_cols])

    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    df["cluster"] = kmeans.fit_predict(rfm_scaled)

    # Map clusters by average monetary & recency rank
    cluster_summary = df.groupby("cluster")[["recency_days", "monetary"]].mean()
    ordered_clusters = cluster_summary.sort_values(by=["monetary", "recency_days"], ascending=[False, True]).index.tolist()
    segment_names = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk / Hibernating"]
    cluster_map = {cid: segment_names[idx] for idx, cid in enumerate(ordered_clusters)}
    df["segment"] = df["cluster"].map(cluster_map)

    # 2. Churn Prediction (Target: Inactive for > 180 days)
    df["is_churned"] = (df["recency_days"] > 180).astype(int)
    feature_cols = ["frequency", "monetary", "avg_order_value", "avg_delay_days", "avg_review_score"]
    X = df[feature_cols]
    y = df["is_churned"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    mlflow.set_experiment("Olist_Customer_Churn")
    with mlflow.start_run(run_name="RandomForest_Churn_Model"):
        clf = RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42, n_jobs=-1)
        clf.fit(X_train, y_train)

        probs = clf.predict_proba(X_test)[:, 1]
        auc = roc_auc_score(y_test, probs)

        mlflow.log_metric("roc_auc", auc)
        mlflow.sklearn.log_model(clf, "rf_churn_model", skops_trusted_types=["sklearn.tree._tree.Tree"])

        print(f"\n--- CHURN MODEL EVALUATION ---")
        print(f"ROC-AUC Score: {auc:.4f}")

    df["churn_probability"] = np.round(clf.predict_proba(X)[:, 1], 4)

    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/customer_segments_churn.csv", index=False)

    print("\n--- CUSTOMER SEGMENTATION SUMMARY ---")
    summary = df.groupby("segment").agg(
        customers=("customer_unique_id", "count"),
        avg_recency=("recency_days", "mean"),
        avg_monetary=("monetary", "mean"),
        avg_churn_prob=("churn_probability", "mean")
    ).round(2)
    print(summary.to_string())
    print("\nSaved customer segments & churn predictions to data/processed/customer_segments_churn.csv!")

if __name__ == "__main__":
    run_segmentation_and_churn()
