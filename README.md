# Indian E-Commerce / Quick-Commerce Customer Churn & Retention Dashboard

**SAP E2E Capstone Project** combining **SQL, Python ML, Excel, SAP Analytics Cloud (SAC), and Generative AI** — modeled on Blinkit, Swiggy Instamart, Zepto, and Myntra operations across Tier 1, Tier 2, and Tier 3 Indian cities.

## Ready-to-Upload Portal Files
- **`submission/Project_File1_Presentation.pptx`** — 14-slide executive presentation deck (`< 30 MB`)
- **`submission/Project_File2_Capstone_Report.pdf`** — Formal Capstone Project Report (`< 30 MB`)
- **`submission/UPLOAD_FORM_TEXT.txt`** — Copy-paste **Project Title** & **Problem Statement**

## Project Structure
- `data/raw/` — Synthetic Indian quick-commerce dataset (`dim_customer`, `dim_product`, `fact_orders`, `fact_campaigns`)
- `data/processed/` — SQLite database (`qcomm_churn.db`), `cohort_retention.csv`, `rfm_segments.csv`, `scored_customers.csv`, `sac_churn_planning_model.csv`
- `sql/` — `schema.sql` (Star Schema + Views) & `cohort_and_rfm.sql` (8 analytical queries)
- `scripts/` — End-to-end reproducible Python pipeline (`01` through `07`)
- `outputs/charts/` — 8 high-resolution publication charts
- `outputs/QuickCommerce_Churn_Workbook.xlsx` — Live formula-driven Excel dashboard & ROI Simulator
- `outputs/genai_winback_playbook.md` — Personalized WhatsApp, Push & Email win-back copy
- `docs/SAC_BUILD_GUIDE.md` — Step-by-step SAP Analytics Cloud Story, Manual Planning & Data Action guide
- `notebooks/qcomm_churn_analysis.ipynb` — Clean Jupyter Notebook
- `app/dashboard.py` — Interactive Streamlit dashboard & GenAI copilot

## How to Run the Live Dashboard
```powershell
C:\sap_qcomm_venv\Scripts\streamlit.exe run app/dashboard.py
```
