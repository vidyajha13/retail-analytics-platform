# 03. Statistical EDA & Hypothesis Testing Report

## 1. Descriptive Statistics (Order Value - BRL)
- **Mean Order Value:** R$ 159.56 (Right-skewed due to high-ticket electronics/furniture)
- **Median Order Value:** R$ 105.28
- **Mode Order Value:** R$ 77.57
- **Standard Deviation:** R$ 217.49
- **IQR Outlier Threshold:** > R$ 347.70 (7,517 high-value outlier orders identified)

## 2. Correlation Analysis
- **Delivery Delay vs. Review Score (Pearson r):** -0.2616 (p-value: 0.0000e+00)
- **Interpretation:** Significant negative correlation - as delivery delay increases, customer satisfaction drops sharply.

## 3. Hypothesis Test (Welch's Two-Sample t-test)
- **Null Hypothesis (H0):** Mean review score is equal for On-Time and Late deliveries.
- **Alternative Hypothesis (H1):** Mean review score differs significantly between On-Time and Late deliveries.
- **On-Time Mean Review (n=89,443):** 4.29 / 5.00
- **Late Delivery Mean Review (n=6,381):** 2.27 / 5.00
- **t-statistic:** 100.74 | **p-value:** 0.0000e+00
- **Conclusion:** Since p < 0.05, we **reject H0**. Late deliveries cause a statistically significant drop of **2.02 stars** in customer ratings.
