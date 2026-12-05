# 02. Data Quality & Reconciliation Audit Report

## 1. Executive Summary
Automated data quality checks were executed on 
etail_db (
aw vs nalytics schemas) covering **Completeness, Uniqueness, Consistency, and Financial Reconciliation**.

## 2. Audit Results Table
| Quality Pillar | Check Description | Result / Count | Status |
| :--- | :--- | :--- | :--- |
| **Uniqueness** | Total Orders vs Unique order_id | 99,441 rows / 99,441 unique | PASS (0 Duplicates) |
| **Completeness** | Delivered orders missing delivery timestamp | 8 orders | WARNING (Handled in dbt) |
| **Consistency** | Orders delivered before purchase timestamp | 0 anomalies | PASS |
| **Referential Integrity** | Order items with missing product_id | 0 orphan records | PASS |
| **Reconciliation** | Orders with > R$ 1.00 payment vs item mismatch | 249 / 98,665 orders | LOGGED (Vouchers/Rounding) |

## 3. Financial Reconciliation Summary
- **Total Billed (Price + Freight):** R$ 15,843,409.78
- **Total Payments Collected:** R$ 15,846,280.17
- **Variance:** R$ 2,870.39 (Explained by promotional vouchers and multi-installment rounding).

## 4. Corrective Actions Taken in Pipeline
1. **Primary Key Deduplication:** Enforced via ingestion/validators.py before raw ingestion.
2. **Null Handling:** COALESCE() applied in dbt_project/models/staging/ for missing English category translations and review scores.
3. **Automated Schema Tests:** Configured unique, 
ot_null, and 
elationships tests in dbt_project/models/marts/schema.yml.
