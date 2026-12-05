import os
import warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
import mlflow
import mlflow.lightgbm
from sqlalchemy import create_engine, URL
from sklearn.metrics import mean_absolute_error, mean_squared_error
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

def fetch_daily_demand():
    engine = create_engine(db_url)
    query = """
    SELECT
        oi.order_date::DATE AS ds,
        p.category_name,
        COUNT(oi.order_item_id) AS units_sold,
        SUM(oi.price) AS revenue
    FROM analytics.fct_order_items oi
    JOIN analytics.dim_products p ON oi.product_id = p.product_id
    WHERE oi.order_status = 'delivered'
      AND oi.order_date IS NOT NULL
    GROUP BY 1, 2
    ORDER BY 1, 2;
    """
    return pd.read_sql(query, engine)

def create_features(df):
    df = df.sort_values(["category_name", "ds"]).copy()
    df["day_of_week"] = pd.to_datetime(df["ds"]).dt.dayofweek
    df["month"] = pd.to_datetime(df["ds"]).dt.month
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

    for lag in [1, 7, 14]:
        df[f"lag_{lag}"] = df.groupby("category_name")["units_sold"].shift(lag)

    df["rolling_mean_7"] = df.groupby("category_name")["units_sold"].transform(
        lambda x: x.shift(1).rolling(7).mean()
    )
    df["rolling_std_7"] = df.groupby("category_name")["units_sold"].transform(
        lambda x: x.shift(1).rolling(7).std()
    )
    return df.dropna()

def train_and_evaluate():
    print("Fetching daily demand data from PostgreSQL marts...")
    raw_df = fetch_daily_demand()

    # Focus on top 10 categories by volume for clean forecasting
    top_cats = raw_df.groupby("category_name")["units_sold"].sum().nlargest(10).index
    df = raw_df[raw_df["category_name"].isin(top_cats)].copy()

    # Fill missing dates per category with 0 sales
    all_dates = pd.date_range(df["ds"].min(), df["ds"].max(), freq="D")
    grid = pd.MultiIndex.from_product([all_dates, top_cats], names=["ds", "category_name"]).to_frame(index=False)
    df["ds"] = pd.to_datetime(df["ds"])
    df = grid.merge(df, on=["ds", "category_name"], how="left").fillna({"units_sold": 0, "revenue": 0})

    feat_df = create_features(df)
    feat_df["category_code"] = feat_df["category_name"].astype("category").cat.codes

    # Time-based train/test split (last 30 days as test set)
    cutoff_date = feat_df["ds"].max() - pd.Timedelta(days=30)
    train = feat_df[feat_df["ds"] <= cutoff_date]
    test = feat_df[feat_df["ds"] > cutoff_date].copy()

    features = ["category_code", "day_of_week", "month", "is_weekend", "lag_1", "lag_7", "lag_14", "rolling_mean_7", "rolling_std_7"]
    X_train, y_train = train[features], train["units_sold"]
    X_test, y_test = test[features], test["units_sold"]

    # 1. Seasonal Naive Baseline (lag_7)
    naive_mae = mean_absolute_error(y_test, test["lag_7"])
    naive_rmse = np.sqrt(mean_squared_error(y_test, test["lag_7"]))

    # 2. LightGBM Model + MLflow Tracking
    mlflow.set_experiment("Olist_Demand_Forecasting")
    with mlflow.start_run(run_name="LightGBM_Top10_Categories"):
        params = {
            "objective": "regression",
            "metric": "rmse",
            "learning_rate": 0.05,
            "num_leaves": 31,
            "n_estimators": 300,
            "random_state": 42,
            "verbose": -1
        }
        model = lgb.LGBMRegressor(**params)
        model.fit(X_train, y_train)

        preds = np.maximum(0, model.predict(X_test))
        lgb_mae = mean_absolute_error(y_test, preds)
        lgb_rmse = np.sqrt(mean_squared_error(y_test, preds))

        mlflow.log_params(params)
        mlflow.log_metric("naive_mae", naive_mae)
        mlflow.log_metric("naive_rmse", naive_rmse)
        mlflow.log_metric("lgbm_mae", lgb_mae)
        mlflow.log_metric("lgbm_rmse", lgb_rmse)
        mlflow.lightgbm.log_model(model, "lightgbm_demand_model")

        print(f"\n--- MODEL EVALUATION (30-Day Holdout) ---")
        print(f"Naive Baseline (Lag-7) -> MAE: {naive_mae:.2f} | RMSE: {naive_rmse:.2f}")
        print(f"LightGBM Regressor     -> MAE: {lgb_mae:.2f} | RMSE: {lgb_rmse:.2f}")

    # 3. Business Inventory Metrics: Safety Stock & Reorder Point (Lead Time = 7 days, Z = 1.65 for 95% service level)
    test["predicted_demand"] = preds
    inventory_plan = test.groupby("category_name").agg(
        avg_daily_forecast=("predicted_demand", "mean"),
        demand_std=("predicted_demand", "std")
    ).reset_index()

    lead_time_days = 7
    z_score = 1.65  # 95% service level
    inventory_plan["safety_stock"] = np.ceil(z_score * inventory_plan["demand_std"].fillna(0) * np.sqrt(lead_time_days))
    inventory_plan["reorder_point"] = np.ceil((inventory_plan["avg_daily_forecast"] * lead_time_days) + inventory_plan["safety_stock"])

    os.makedirs("data/processed", exist_ok=True)
    test[["ds", "category_name", "units_sold", "predicted_demand"]].to_csv("data/processed/demand_forecasts.csv", index=False)
    inventory_plan.to_csv("data/processed/inventory_reorder_plan.csv", index=False)

    print("\n--- INVENTORY REORDER PLAN (Top Categories) ---")
    print(inventory_plan.to_string(index=False))
    print("\nSaved forecasts & inventory plan to data/processed/!")

if __name__ == "__main__":
    train_and_evaluate()
