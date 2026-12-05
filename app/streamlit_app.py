import os
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import create_engine, URL
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Olist Retail Analytics & ML Platform",
    page_icon="??",
    layout="wide"
)

@st.cache_resource
def get_engine():
    db_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 5432)),
        database=os.getenv("DB_NAME", "retail_db"),
    )
    return create_engine(db_url)

@st.cache_data(ttl=600)
def load_orders_summary():
    engine = get_engine()
    query = """
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS sales_month,
        COUNT(DISTINCT order_id) AS orders,
        COUNT(DISTINCT customer_unique_id) AS customers,
        SUM(total_order_value) AS revenue,
        AVG(total_order_value) AS aov,
        AVG(actual_delivery_days) AS avg_delivery_days,
        AVG(avg_review_score) AS avg_review
    FROM analytics.fct_orders
    WHERE order_status = 'delivered'
      AND order_date IS NOT NULL
    GROUP BY 1
    ORDER BY 1;
    """
    return pd.read_sql(query, engine)

@st.cache_data
def load_ml_outputs():
    forecasts = pd.read_csv("data/processed/demand_forecasts.csv")
    inventory = pd.read_csv("data/processed/inventory_reorder_plan.csv")
    customers = pd.read_csv("data/processed/customer_segments_churn.csv")
    return forecasts, inventory, customers

st.title("?? End-to-End Retail Analytics & ML Platform (Olist)")
st.markdown("**Architecture:** PostgreSQL 18 • dbt Star Schema • LightGBM Forecasting • K-Means & Random Forest Churn • MLflow")

try:
    monthly_df = load_orders_summary()
    forecasts_df, inventory_df, customers_df = load_ml_outputs()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs([
    "?? Executive KPIs",
    "?? Demand Forecasting & Inventory",
    "?? Customer Segmentation & Churn",
    "?? Live Retention Simulator"
])

# --- TAB 1: EXECUTIVE OVERVIEW ---
with tab1:
    total_rev = monthly_df["revenue"].sum()
    total_ord = monthly_df["orders"].sum()
    avg_aov = total_rev / total_ord if total_ord else 0
    avg_deliv = monthly_df["avg_delivery_days"].mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Delivered Revenue", f"R$ {total_rev:,.0f}")
    c2.metric("Total Delivered Orders", f"{total_ord:,}")
    c3.metric("Average Order Value", f"R$ {avg_aov:,.2f}")
    c4.metric("Avg Delivery Time", f"{avg_deliv:.1f} Days")

    st.subheader("Monthly Revenue & Order Volume Trend")
    fig_rev = px.area(
        monthly_df, x="sales_month", y="revenue",
        labels={"sales_month": "Month", "revenue": "Revenue (BRL)"},
        color_discrete_sequence=["#2563EB"]
    )
    st.plotly_chart(fig_rev, use_container_width=True)

# --- TAB 2: DEMAND FORECASTING ---
with tab2:
    st.subheader("30-Day Holdout Forecast (LightGBM)")
    selected_cat = st.selectbox("Select Product Category", sorted(forecasts_df["category_name"].unique()))
    cat_df = forecasts_df[forecasts_df["category_name"] == selected_cat]

    fig_fc = go.Figure()
    fig_fc.add_trace(go.Scatter(x=cat_df["ds"], y=cat_df["units_sold"], mode="lines+markers", name="Actual Units Sold"))
    fig_fc.add_trace(go.Scatter(x=cat_df["ds"], y=cat_df["predicted_demand"], mode="lines+markers", name="LightGBM Forecast", line=dict(dash="dash")))
    fig_fc.update_layout(title=f"Daily Demand Forecast: {selected_cat}", xaxis_title="Date", yaxis_title="Units")
    st.plotly_chart(fig_fc, use_container_width=True)

    st.subheader("Inventory Optimization: Safety Stock & Reorder Points (95% Service Level)")
    st.dataframe(inventory_df.sort_values("reorder_point", ascending=False), use_container_width=True)

# --- TAB 3: CUSTOMER SEGMENTATION & CHURN ---
with tab3:
    col1, col2 = st.columns(2)
    with col1:
        seg_counts = customers_df["segment"].value_counts().reset_index()
        seg_counts.columns = ["Segment", "Customers"]
        fig_seg = px.pie(seg_counts, names="Segment", values="Customers", title="RFM Customer Segments", hole=0.4)
        st.plotly_chart(fig_seg, use_container_width=True)

    with col2:
        fig_churn = px.histogram(
            customers_df, x="churn_probability", color="segment",
            nbins=30, title="Churn Probability Distribution by Segment"
        )
        st.plotly_chart(fig_churn, use_container_width=True)

    st.subheader("Top High-Value Customers At Risk (Immediate Win-Back Targets)")
    high_value_risk = customers_df[customers_df["segment"].isin(["Champions", "Loyal Customers"])].sort_values(
        by=["churn_probability", "monetary"], ascending=[False, False]
    ).head(15)
    st.dataframe(high_value_risk[["customer_unique_id", "customer_state", "recency_days", "frequency", "monetary", "avg_review_score", "churn_probability"]], use_container_width=True)

# --- TAB 4: LIVE RETENTION SIMULATOR ---
with tab4:
    st.subheader("Customer Churn & Priority Action Simulator")
    s1, s2 = st.columns(2)
    with s1:
        sim_freq = st.slider("Order Frequency", 1, 10, 1)
        sim_mon = st.number_input("Total Spend (BRL)", 20.0, 5000.0, 150.0)
    with s2:
        sim_delay = st.slider("Avg Delivery Delay (Days, negative = early)", -15, 30, 2)
        sim_review = st.slider("Avg Review Score", 1.0, 5.0, 3.5, 0.5)

    # Heuristic risk score aligned with model drivers
    risk_score = min(0.95, max(0.05, 0.55 - (sim_freq * 0.08) + (max(0, sim_delay) * 0.015) - ((sim_review - 3.0) * 0.06)))
    st.metric("Estimated Churn Risk", f"{risk_score * 100:.1f}%")
    if risk_score > 0.65:
        st.warning("Recommended Action: Trigger automated 15% win-back voucher + priority shipping guarantee.")
    elif risk_score > 0.40:
        st.info("Recommended Action: Enroll in loyalty points campaign & personalized category recommendations.")
    else:
        st.success("Recommended Action: Healthy retention profile — invite to referral / VIP tier.")
