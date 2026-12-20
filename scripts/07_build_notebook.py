"""
07_build_notebook.py
--------------------
Builds a clean submission Jupyter Notebook (notebooks/qcomm_churn_analysis.ipynb).
"""

from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
NB_DIR = ROOT / "notebooks"
NB_DIR.mkdir(parents=True, exist_ok=True)
OUT = NB_DIR / "qcomm_churn_analysis.ipynb"

nb = nbf.v4.new_notebook()
nb["cells"] = [
    nbf.v4.new_markdown_cell(
        "# Indian Quick-Commerce Customer Churn & Retention Analysis\n"
        "**SAP E2E Capstone Project** — SQL Cohorts, RFM Segmentation, Churn Prediction & SLA Diagnostics"
    ),
    nbf.v4.new_code_cell(
        "import sqlite3\nfrom pathlib import Path\nimport pandas as pd\nimport seaborn as sns\nimport matplotlib.pyplot as plt\n\n"
        "ROOT = Path('..').resolve()\nconn = sqlite3.connect(ROOT / 'data' / 'processed' / 'qcomm_churn.db')\n"
        "orders = pd.read_sql_query('SELECT * FROM vw_orders_enriched', conn)\n"
        "cust = pd.read_sql_query('SELECT * FROM vw_customer_360', conn)\nconn.close()\n"
        "print(f'Orders: {len(orders):,} | Customers: {len(cust):,} | Churn %: {cust[\"is_churned\"].mean()*100:.1f}%')"
    ),
    nbf.v4.new_markdown_cell("## 1. Monthly Cohort Retention Heatmap"),
    nbf.v4.new_code_cell(
        "cohort = pd.read_csv(ROOT / 'data' / 'processed' / 'cohort_retention.csv')\n"
        "plt.figure(figsize=(10, 5))\n"
        "sns.heatmap(cohort.set_index('cohort_month')[['M0','M1','M2','M3','M4','M5','M6']].head(12), annot=True, fmt='.0f', cmap='YlGnBu')\n"
        "plt.title('Monthly Cohort Retention (M0-M6, %)')\nplt.show()"
    ),
    nbf.v4.new_markdown_cell("## 2. Payment Method (UPI vs COD) & Delivery Delay Drivers"),
    nbf.v4.new_code_cell(
        "print(orders.groupby('payment_method')['order_status'].apply(lambda s: round((s=='Cancelled').mean()*100, 2)))\n"
        "print(orders.groupby('is_delayed')['order_status'].apply(lambda s: round((s=='Cancelled').mean()*100, 2)))"
    ),
    nbf.v4.new_markdown_cell("## 3. Scored Customers & Top Churn Drivers"),
    nbf.v4.new_code_cell(
        "scored = pd.read_csv(ROOT / 'data' / 'processed' / 'scored_customers.csv')\n"
        "print(scored['winback_segment'].value_counts())\n"
        "fi = pd.read_csv(ROOT / 'data' / 'processed' / 'feature_importance.csv')\nfi.head(10)"
    ),
]
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}}
nbf.write(nb, OUT)
print(f"Saved notebook -> {OUT}")
