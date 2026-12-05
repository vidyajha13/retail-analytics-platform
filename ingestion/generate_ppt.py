from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

def create_presentation():
    prs = Presentation()
    navy = RGBColor(31, 78, 120)
    dark = RGBColor(40, 40, 40)

    def add_slide(title_text, bullets):
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        title = slide.shapes.title
        title.text = title_text
        title.text_frame.paragraphs[0].font.color.rgb = navy
        title.text_frame.paragraphs[0].font.bold = True
        title.text_frame.paragraphs[0].font.size = Pt(28)

        tf = slide.placeholders[1].text_frame
        tf.clear()
        for idx, b in enumerate(bullets):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.text = b
            p.font.size = Pt(18)
            p.font.color.rgb = dark
            p.space_after = Pt(12)

    # Slide 1: Title
    s0 = prs.slides.add_slide(prs.slide_layouts[0])
    s0.shapes.title.text = "Olist E-Commerce Retail Analytics & ML Platform"
    s0.shapes.title.text_frame.paragraphs[0].font.color.rgb = navy
    s0.placeholders[1].text = "End-to-End Business Intelligence, Data Engineering & Predictive Analytics Report\nPrepared by: Jigyasa Jha"

    # Slide 2: Business Problem & Objectives
    add_slide("1. Business Problem & Strategic Objectives", [
        "Challenge: Rapid GMV growth accompanied by low repeat purchases and regional SLA delays.",
        "Objective 1: Quantify the impact of late deliveries on customer satisfaction (review scores).",
        "Objective 2: Optimize inventory reorder points across top revenue categories.",
        "Objective 3: Segment customers using RFM clustering to target high-value churn risks."
    ])

    # Slide 3: Modern Data Architecture
    add_slide("2. End-to-End Data & ML Architecture", [
        "Ingestion & Audit: Python validation scripts + automated reconciliation into PostgreSQL (raw).",
        "Data Warehouse: dbt Star Schema (fct_orders, fct_order_items, dim_customers, dim_products, dim_date).",
        "Orchestration & Scale: Apache Airflow DAG scheduling + PySpark distributed ETL pipeline.",
        "BI & ML Layer: Excel Executive Workbook, Power BI Dashboard, LightGBM & Random Forest (MLflow)."
    ])

    # Slide 4: Data Quality & Reconciliation Findings
    add_slide("3. Data Quality & Financial Reconciliation", [
        "100% Primary Key uniqueness enforced across 99,441 orders and 112,650 line items.",
        "Referential integrity verified with zero orphan product or customer records.",
        "Financial reconciliation matched item billing vs payment installments within voucher tolerances.",
        "Automated dbt schema tests (unique, not_null, relationships) prevent downstream dashboard corruption."
    ])

    # Slide 5: Statistical & Logistics Root Cause Analysis
    add_slide("4. Logistics SLA & Statistical Hypothesis Findings", [
        "Welch's t-test confirms late deliveries cause a statistically significant 2.02-star rating drop (p < 0.0001).",
        "On-Time Orders (n = 89,443) average 4.29 / 5.00 stars vs. Late Orders (n = 6,381) at 2.27 / 5.00 stars.",
        "Delivery delay shows a strong negative correlation (r = -0.2616) with review scores.",
        "Action: Renegotiate carrier SLAs in high-delay states and flag orders exceeding estimated dispatch windows."
    ])

    # Slide 6: Demand Forecasting & Inventory Optimization
    add_slide("5. Demand Forecasting & Safety Stock Plan", [
        "Trained LightGBM Regressor with lag (1, 7, 14-day) and 7-day rolling window features.",
        "Calculated 95% service-level Safety Stock and Reorder Points (7-day lead time) for top categories.",
        "Top Reorder Targets: Health & Beauty (224 units), Bed Bath Table (170 units), Housewares (168 units).",
        "Impact: Prevents stockouts during peak demand while avoiding excess working capital lockup."
    ])

    # Slide 7: Customer Segmentation & Churn Strategy
    add_slide("6. RFM Segmentation & Retention Strategy", [
        "K-Means clustering segmented 93,358 unique customers into 4 actionable tiers.",
        "Champions (2,419 users, avg spend R$ 1,160.61): Launch VIP loyalty & early-access perks.",
        "At Risk / Hibernating (37,448 users, 61% churn risk): Deploy automated win-back discount campaigns.",
        "Random Forest churn classifier + live Streamlit simulator prioritizes high-LTV retention outreach."
    ])

    # Slide 8: Business Recommendations & Next Steps
    add_slide("7. Strategic Recommendations & Expected ROI", [
        "1. Logistics SLA Reform: Target regional carrier bottlenecks to recover +1.5 stars on delayed routes.",
        "2. Automated Reordering: Integrate LightGBM reorder alerts into seller inventory portals.",
        "3. Freight Margin Optimization: Audit categories with >25% freight-to-price ratio for bundle shipping.",
        "4. Production Deployment: Schedule daily Airflow DAG runs feeding live Power BI & Streamlit apps."
    ])

    out_path = "docs/Olist_Executive_Presentation.pptx"
    prs.save(out_path)
    print(f"Successfully generated client presentation: {out_path}")

if __name__ == "__main__":
    create_presentation()
