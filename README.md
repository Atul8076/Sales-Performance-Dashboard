# Sales Performance Dashboard

## 1. Problem Statement
A mid-sized retail and e-commerce company generates thousands of daily order records across multiple regions and product categories, but raw transactional exports suffer from duplicate entries, missing values, negative sales figures, and inconsistent date formats. This project builds an automated Python, SQL, and dashboard pipeline to clean the sales data, reconcile totals across tools, and deliver actionable revenue insights.

## 2. Key Reconciled Results
- **Total Clean Orders:** 3,000 (from 3,035 raw records; 35 duplicates removed)
- **Total Units Sold:** 6,099
- **Total Sales Revenue:** 37,576,533.73 (0.0000% difference between Python and SQL)
- **Total Profit:** 10,891,172.44 (28.98% profit margin)
- **Average Order Value (AOV):** 12,525.51
- **Top Region:** West (10,874,410.67 revenue) | Highest Margin: South (29.54%)
- **#1 Product:** Bluetooth Speaker (PROD-008) (3,401,372.52 revenue, 150 units)
- **Peak Month:** October 2025 (2,323,696.72 revenue, +49.50% MoM growth)

## 3. Folder Structure
- `app/streamlit_app.py`: Interactive Streamlit dashboard (5 KPIs, 3 Slicers)
- `data/raw/` & `data/clean/`: Raw CSVs, Cleaned CSVs, and `data_quality_log.csv`
- `docs/`: Synopsis, SRS, Data Dictionary, Excel Workbook, and Final Report
- `notebooks/Analysis.ipynb`: Step-by-step Jupyter Notebook analysis
- `reports/`: 4 PNG charts, 7 SQL CSV outputs, `kpis.json`, and `test_results.csv`
- `sql/`: Star schema DDL (`schema.sql`) and 7 analytical queries (`queries.sql`)
- `src/` & `tests/`: ETL scripts and automated verification suite (5/5 PASS)

## 4. How to Run in 5 Steps
1. `python3 src/01_generate_data.py`
2. `python3 src/02_clean_data.py`
3. `python3 src/03_load_and_query_sql.py`
4. `python3 src/04_analysis_and_charts.py`
5. `python3 tests/test_pipeline.py`

## 5. Data Source, Assumptions & AI Usage
- **Data Source:** Reproducible synthetic retail dataset (`seed=42`) covering 2024–2025 orders across 4 regions and 4 categories.
- **Assumptions:** Missing discounts imputed as `0.0`; missing regions mapped from `customers.csv`; negative sales entries corrected using `abs()`.
- **AI Usage:** Used AI assistance for boilerplate structuring and documentation formatting; all scripts, SQL queries, and metrics were executed and verified locally (5/5 PASS).
- **GitHub Repository:** https://github.com/Atul8076/Sales-Performance-Dashboard
