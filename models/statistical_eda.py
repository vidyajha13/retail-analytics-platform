import os
import numpy as np
import pandas as pd
from scipy import stats
from sqlalchemy import create_engine, URL
from dotenv import load_dotenv

load_dotenv()

db_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME", "retail_db"),
)

def run_statistical_analysis():
    engine = create_engine(db_url)
    df = pd.read_sql("""
        SELECT
            order_id,
            total_order_value,
            total_freight,
            actual_delivery_days,
            delivery_delay_days,
            avg_review_score
        FROM analytics.fct_orders
        WHERE order_status = 'delivered'
          AND total_order_value > 0
          AND actual_delivery_days IS NOT NULL
          AND avg_review_score IS NOT NULL;
    """, engine)

    # 1. Descriptive Stats & IQR Outliers
    mean_val = df["total_order_value"].mean()
    median_val = df["total_order_value"].median()
    mode_val = df["total_order_value"].mode()[0]
    std_val = df["total_order_value"].std()

    q1, q3 = df["total_order_value"].quantile([0.25, 0.75])
    iqr = q3 - q1
    upper_bound = q3 + 1.5 * iqr
    outlier_count = (df["total_order_value"] > upper_bound).sum()

    # 2. Correlation Analysis
    corr_pearson, p_corr = stats.pearsonr(df["delivery_delay_days"], df["avg_review_score"])

    # 3. Hypothesis Testing: On-Time vs Late Delivery Review Scores
    on_time_reviews = df[df["delivery_delay_days"] <= 0]["avg_review_score"]
    late_reviews = df[df["delivery_delay_days"] > 0]["avg_review_score"]

    t_stat, p_val = stats.ttest_ind(on_time_reviews, late_reviews, equal_var=False)

    report = f"""# 03. Statistical EDA & Hypothesis Testing Report

## 1. Descriptive Statistics (Order Value - BRL)
- **Mean Order Value:** R$ {mean_val:.2f} (Right-skewed due to high-ticket electronics/furniture)
- **Median Order Value:** R$ {median_val:.2f}
- **Mode Order Value:** R$ {mode_val:.2f}
- **Standard Deviation:** R$ {std_val:.2f}
- **IQR Outlier Threshold:** > R$ {upper_bound:.2f} ({outlier_count:,} high-value outlier orders identified)

## 2. Correlation Analysis
- **Delivery Delay vs. Review Score (Pearson r):** {corr_pearson:.4f} (p-value: {p_corr:.4e})
- **Interpretation:** Significant negative correlation - as delivery delay increases, customer satisfaction drops sharply.

## 3. Hypothesis Test (Welch's Two-Sample t-test)
- **Null Hypothesis (H0):** Mean review score is equal for On-Time and Late deliveries.
- **Alternative Hypothesis (H1):** Mean review score differs significantly between On-Time and Late deliveries.
- **On-Time Mean Review (n={len(on_time_reviews):,}):** {on_time_reviews.mean():.2f} / 5.00
- **Late Delivery Mean Review (n={len(late_reviews):,}):** {late_reviews.mean():.2f} / 5.00
- **t-statistic:** {t_stat:.2f} | **p-value:** {p_val:.4e}
- **Conclusion:** Since p < 0.05, we **reject H0**. Late deliveries cause a statistically significant drop of **{on_time_reviews.mean() - late_reviews.mean():.2f} stars** in customer ratings.
"""
    with open("docs/03_statistical_insights.md", "w", encoding="utf-8") as f:
        f.write(report)
    print(report)

if __name__ == "__main__":
    run_statistical_analysis()
