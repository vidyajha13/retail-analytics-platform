import os
import pandas as pd
from sqlalchemy import create_engine, URL
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, LineChart, Reference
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

def build_excel_workbook():
    engine = create_engine(db_url)

    # 1. Fetch Category Data
    cat_df = pd.read_sql("""
        SELECT
            COALESCE(p.category_name, 'unknown') AS category,
            COUNT(DISTINCT oi.order_id) AS total_orders,
            COUNT(oi.order_item_id) AS units_sold,
            ROUND(SUM(oi.price)::NUMERIC, 2) AS product_revenue,
            ROUND(SUM(oi.freight_value)::NUMERIC, 2) AS total_freight,
            ROUND(AVG(o.avg_review_score)::NUMERIC, 2) AS avg_review
        FROM analytics.fct_order_items oi
        JOIN analytics.dim_products p ON oi.product_id = p.product_id
        JOIN analytics.fct_orders o ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY 1
        ORDER BY product_revenue DESC
        LIMIT 20;
    """, engine)

    # 2. Fetch State Logistics SLA Data
    state_df = pd.read_sql("""
        SELECT
            c.customer_state AS state,
            COUNT(DISTINCT o.order_id) AS delivered_orders,
            SUM(CASE WHEN o.delivery_delay_days <= 0 THEN 1 ELSE 0 END) AS on_time_orders,
            ROUND(AVG(o.actual_delivery_days)::NUMERIC, 1) AS avg_delivery_days,
            ROUND(AVG(o.avg_review_score)::NUMERIC, 2) AS avg_review_score,
            ROUND(SUM(o.total_order_value)::NUMERIC, 2) AS total_gmv
        FROM analytics.fct_orders o
        JOIN analytics.dim_customers c ON o.customer_unique_id = c.customer_unique_id
        WHERE o.order_status = 'delivered'
        GROUP BY 1
        ORDER BY delivered_orders DESC;
    """, engine)

    # 3. Fetch Monthly Trend Data
    monthly_df = pd.read_sql("""
        SELECT
            TO_CHAR(DATE_TRUNC('month', order_date), 'YYYY-MM') AS sales_month,
            COUNT(DISTINCT order_id) AS orders,
            ROUND(SUM(total_order_value)::NUMERIC, 2) AS revenue
        FROM analytics.fct_orders
        WHERE order_status = 'delivered' AND order_date IS NOT NULL
        GROUP BY 1
        ORDER BY 1;
    """, engine)

    wb = Workbook()
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    kpi_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9")
    )

    # --- TAB 1: EXECUTIVE SUMMARY (Dynamic Excel Formulas) ---
    ws_exec = wb.active
    ws_exec.title = "Executive_Summary"
    ws_exec["A1"] = "OLIST RETAIL ANALYTICS — EXECUTIVE SUMMARY REPORT"
    ws_exec["A1"].font = Font(size=14, bold=True, color="1F4E78")

    kpis = [
        ("Total Delivered Orders (All States)", "=SUM(State_Logistics_SLA!B2:B28)", "#,##0"),
        ("Total GMV (BRL)", "=SUM(State_Logistics_SLA!G2:G28)", "R$ #,##0.00"),
        ("Overall On-Time Delivery %", "=SUM(State_Logistics_SLA!C2:C28)/B3", "0.0%"),
        ("Top 20 Categories Revenue", "=SUM(Category_Performance!D2:D21)", "R$ #,##0.00"),
        ("Avg Freight-to-Price Ratio (Top 20)", "=AVERAGE(Category_Performance!G2:G21)", "0.0%"),
    ]
    ws_exec["A3"] = "Executive KPI"
    ws_exec["B3"] = "Value (Live Formula)"
    for col in ["A3", "B3"]:
        ws_exec[col].fill = header_fill
        ws_exec[col].font = header_font

    for idx, (label, formula, num_fmt) in enumerate(kpis, start=4):
        ws_exec[f"A{idx}"] = label
        ws_exec[f"A{idx}"].font = Font(bold=True)
        ws_exec[f"A{idx}"].fill = kpi_fill
        ws_exec[f"B{idx}"] = formula
        ws_exec[f"B{idx}"].number_format = num_fmt
        ws_exec[f"B{idx}"].font = Font(bold=True, size=11)

    # Monthly table on Executive Summary for Line Chart
    ws_exec["D3"] = "Sales Month"
    ws_exec["E3"] = "Orders"
    ws_exec["F3"] = "Revenue (BRL)"
    ws_exec["G3"] = "MoM Growth %"
    for col in ["D3", "E3", "F3", "G3"]:
        ws_exec[col].fill = header_fill
        ws_exec[col].font = header_font

    for i, row in monthly_df.iterrows():
        r = i + 4
        ws_exec[f"D{r}"] = row["sales_month"]
        ws_exec[f"E{r}"] = int(row["orders"])
        ws_exec[f"F{r}"] = float(row["revenue"])
        ws_exec[f"F{r}"].number_format = "#,##0.00"
        if i == 0:
            ws_exec[f"G{r}"] = 0.0
        else:
            ws_exec[f"G{r}"] = f"=IFERROR((F{r}-F{r-1})/F{r-1}, 0)"
        ws_exec[f"G{r}"].number_format = "0.0%"

    line_chart = LineChart()
    line_chart.title = "Monthly Revenue Trend (BRL)"
    line_chart.y_axis.title = "Revenue"
    line_chart.x_axis.title = "Month"
    data_ref = Reference(ws_exec, min_col=6, min_row=3, max_row=3 + len(monthly_df))
    cats_ref = Reference(ws_exec, min_col=4, min_row=4, max_row=3 + len(monthly_df))
    line_chart.add_data(data_ref, titles_from_data=True)
    line_chart.set_categories(cats_ref)
    line_chart.width = 18
    line_chart.height = 10
    ws_exec.add_chart(line_chart, "A11")

    # --- TAB 2: CATEGORY PERFORMANCE ---
    ws_cat = wb.create_sheet("Category_Performance")
    cat_headers = ["Category", "Total Orders", "Units Sold", "Product Revenue", "Total Freight", "Avg Review", "Freight Ratio %", "Margin Tier"]
    ws_cat.append(cat_headers)
    for cell in ws_cat[1]:
        cell.fill = header_fill
        cell.font = header_font

    for idx, row in cat_df.iterrows():
        r = idx + 2
        ws_cat.append([
            row["category"], int(row["total_orders"]), int(row["units_sold"]),
            float(row["product_revenue"]), float(row["total_freight"]), float(row["avg_review"]),
            f"=E{r}/D{r}",
            f'=IF(G{r}>0.25, "High Freight Alert", "Healthy Margin")'
        ])
        ws_cat[f"D{r}"].number_format = "#,##0.00"
        ws_cat[f"E{r}"].number_format = "#,##0.00"
        ws_cat[f"G{r}"].number_format = "0.0%"

    bar_chart = BarChart()
    bar_chart.title = "Top 10 Categories by Product Revenue"
    bar_data = Reference(ws_cat, min_col=4, min_row=1, max_row=11)
    bar_cats = Reference(ws_cat, min_col=1, min_row=2, max_row=11)
    bar_chart.add_data(bar_data, titles_from_data=True)
    bar_chart.set_categories(bar_cats)
    bar_chart.width = 18
    bar_chart.height = 11
    ws_cat.add_chart(bar_chart, "J2")

    # --- TAB 3: STATE LOGISTICS SLA ---
    ws_state = wb.create_sheet("State_Logistics_SLA")
    state_headers = ["State", "Delivered Orders", "On-Time Orders", "OTD %", "Avg Delivery Days", "Avg Review", "Total GMV", "SLA Status"]
    ws_state.append(state_headers)
    for cell in ws_state[1]:
        cell.fill = header_fill
        cell.font = header_font

    for idx, row in state_df.iterrows():
        r = idx + 2
        ws_state.append([
            row["state"], int(row["delivered_orders"]), int(row["on_time_orders"]),
            f"=C{r}/B{r}", float(row["avg_delivery_days"]), float(row["avg_review_score"]),
            float(row["total_gmv"]),
            f'=IF(D{r}<0.88, "SLA Breach Risk", "On Target")'
        ])
        ws_state[f"D{r}"].number_format = "0.0%"
        ws_state[f"G{r}"].number_format = "#,##0.00"

    # Auto-fit column widths across sheets
    for ws in wb.worksheets:
        for col in ws.columns:
            max_len = max((len(str(cell.value or "")) for cell in col), default=12)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 32)

    out_path = "excel/Olist_Executive_Analysis.xlsx"
    wb.save(out_path)
    print(f"Successfully generated Excel report with live formulas & charts at: {out_path}")

if __name__ == "__main__":
    build_excel_workbook()
