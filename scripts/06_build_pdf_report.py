"""
06_build_pdf_report.py
----------------------
Generates UPLOAD FILE 2 (submission/Project_File2_Capstone_Report.pdf):
a formal, publication-quality PDF Capstone Project Report (< 30 MB) using ReportLab,
complete with cover page, executive summary, KPI table, SQL schema & results,
ML churn evaluation, embedded high-res charts, SAC planning blueprint,
GenAI win-back playbook, and strategic recommendations.
"""

from pathlib import Path
import json
import sqlite3
import pandas as pd

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, HRFlowable
)

ROOT = Path(__file__).resolve().parent.parent
CHART_DIR = ROOT / "outputs" / "charts"
PROC_DIR = ROOT / "data" / "processed"
DB_PATH = PROC_DIR / "qcomm_churn.db"
KPI_PATH = PROC_DIR / "kpi_summary.json"
SUB_DIR = ROOT / "submission"
SUB_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = SUB_DIR / "Project_File2_Capstone_Report.pdf"

NAVY = colors.HexColor("#0A2A43")
SAP_BLUE = colors.HexColor("#0070F2")
TEAL = colors.HexColor("#00A3A6")
LIGHT_BG = colors.HexColor("#F2F6FA")
BORDER_C = colors.HexColor("#CFD8DC")
SLATE = colors.HexColor("#5B738B")


def header_footer(canvas, doc):
    if doc.page == 1:
        # Dark Navy Cover Page Banner
        w, h = A4
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, h - 14.5 * cm, w, 14.5 * cm, fill=1, stroke=0)
        canvas.setFillColor(SAP_BLUE)
        canvas.rect(0, h - 15.0 * cm, w, 0.5 * cm, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#EBF3FE"))
        canvas.rect(0, 0, w, 2.2 * cm, fill=1, stroke=0)
        canvas.setFillColor(NAVY)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawCentredString(w / 2, 1.0 * cm, "Submitted By: Ruchi Prajapati / Harsh Tandel  |  SAP E2E Capstone Submission  |  2026")
        canvas.restoreState()
        return

    w, h = A4
    canvas.saveState()
    canvas.setStrokeColor(SAP_BLUE)
    canvas.setLineWidth(1.2)
    canvas.line(1.8 * cm, h - 1.4 * cm, w - 1.8 * cm, h - 1.4 * cm)
    canvas.setFillColor(SLATE)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(1.8 * cm, h - 1.2 * cm, "Indian Quick-Commerce Customer Churn & Retention Dashboard — Capstone Report")
    canvas.drawRightString(w - 1.8 * cm, 1.0 * cm, f"Page {doc.page}")
    canvas.drawString(1.8 * cm, 1.0 * cm, "Submitted By: Ruchi Prajapati / Harsh Tandel")
    canvas.restoreState()


def make_table(data, col_widths=None, header_bg=NAVY):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ALIGN", (0, 1), (0, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER_C),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def add_img(story, fname, caption, width_cm=16.8, cap_style=None):
    p = CHART_DIR / fname
    if not p.exists():
        return
    img = Image(str(p))
    aspect = img.imageHeight / float(img.imageWidth)
    img.drawWidth = width_cm * cm
    img.drawHeight = width_cm * aspect * cm
    story.append(img)
    if cap_style:
        story.append(Paragraph(caption, cap_style))
    story.append(Spacer(1, 0.35 * cm))


def main():
    print("Building Upload File 2 (PDF Capstone Report)...")
    kpi = json.loads(KPI_PATH.read_text(encoding="utf-8"))
    cohort = pd.read_csv(PROC_DIR / "cohort_retention.csv")
    rfm = pd.read_csv(PROC_DIR / "rfm_segments.csv")

    conn = sqlite3.connect(DB_PATH)
    pay_df = pd.read_sql_query("""
        SELECT payment_method, COUNT(*) AS orders,
               ROUND(SUM(CASE WHEN order_status='Cancelled' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS cancel_pct,
               ROUND(AVG(customer_rating), 2) AS avg_rating,
               ROUND(SUM(net_order_value_inr)/100000.0, 2) AS gmv_lakhs
        FROM fact_orders GROUP BY payment_method ORDER BY cancel_pct DESC
    """, conn)
    tier_df = pd.read_sql_query("""
        SELECT city_tier, COUNT(*) AS customers,
               ROUND(AVG(is_churned)*100.0, 1) AS churn_pct,
               ROUND(AVG(delay_rate_pct), 1) AS delay_pct,
               ROUND(SUM(CASE WHEN preferred_payment='COD' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS cod_pct
        FROM vw_customer_360 GROUP BY city_tier ORDER BY city_tier
    """, conn)
    conn.close()

    styles = getSampleStyleSheet()
    cover_tag = ParagraphStyle("ctag", fontName="Helvetica-Bold", fontSize=11, textColor=colors.HexColor("#7FC3FF"), spaceAfter=14)
    cover_title = ParagraphStyle("ctitle", fontName="Helvetica-Bold", fontSize=28, leading=34, textColor=colors.white, spaceAfter=16)
    cover_sub = ParagraphStyle("csub", fontName="Helvetica", fontSize=12.5, leading=18, textColor=colors.HexColor("#DCEBFF"))
    h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, textColor=NAVY, spaceBefore=14, spaceAfter=6)
    h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, textColor=SAP_BLUE, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=13.8, alignment=TA_JUSTIFY, spaceAfter=6, textColor=colors.HexColor("#1F2933"))
    bullet = ParagraphStyle("bul", fontName="Helvetica", fontSize=9.5, leading=13.2, leftIndent=14, spaceAfter=4, textColor=colors.HexColor("#1F2933"))
    cap = ParagraphStyle("cap", fontName="Helvetica-Oblique", fontSize=8.2, alignment=TA_CENTER, textColor=SLATE, spaceBefore=3, spaceAfter=6)
    quote = ParagraphStyle("qt", fontName="Helvetica-Oblique", fontSize=8.8, leading=12.5, leftIndent=14, rightIndent=10,
                           backColor=LIGHT_BG, borderPadding=6, textColor=NAVY, spaceAfter=8)

    doc = SimpleDocTemplate(
        str(OUT_PATH), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.9 * cm, bottomMargin=1.8 * cm,
        title="Indian Quick-Commerce Customer Churn & Retention Dashboard — Capstone Report",
    )
    story = []

    # ---- COVER PAGE ----
    story.append(Spacer(1, 2.2 * cm))
    story.append(Paragraph("SAP E2E CAPSTONE PROJECT REPORT", cover_tag))
    story.append(Paragraph("Indian E-Commerce & Quick-Commerce<br/>Customer Churn &amp; Retention Dashboard", cover_title))
    story.append(Paragraph(
        "An End-to-End Analytics, Machine Learning, Revenue Planning &amp; Generative AI Solution<br/>"
        "SQL Cohorts &amp; RFM  •  Python Churn Modeling  •  Excel &amp; SAP Analytics Cloud  •  GenAI Win-Back Playbook",
        cover_sub,
    ))
    story.append(Spacer(1, 5.2 * cm))
    meta_rows = [
        ["Submitted By", "Ruchi Prajapati / Harsh Tandel"],
        ["Project Domain", "Indian Quick-Commerce (Blinkit / Swiggy Instamart / Zepto / Myntra model)"],
        ["Data Coverage", f"June 2025 – November 2026  |  {kpi['total_customers']:,} Customers  |  {kpi['total_orders']:,} Orders"],
        ["Technology Stack", "SQLite (SQL), Python (Pandas, Scikit-Learn, Matplotlib, Streamlit), Excel, SAP Analytics Cloud, GenAI"],
        ["Best Churn Model", f"{kpi['best_model']} (ROC-AUC = {kpi['model_metrics'][kpi['best_model']]['roc_auc']:.3f})"],
        ["Planned Campaign ROI", f"{kpi['campaign_roi_x']:.2f}x  (INR {kpi['campaign_saved_inr']/1e5:.1f} Lakhs Expected Revenue Saved)"],
    ]
    mt = Table(meta_rows, colWidths=[4.8 * cm, 12.2 * cm])
    mt.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.2),
        ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
        ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#243B53")),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, BORDER_C),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(mt)
    story.append(PageBreak())

    # ---- SECTION 1: EXECUTIVE SUMMARY ----
    story.append(Paragraph("1. Executive Summary &amp; Problem Statement", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))
    story.append(Paragraph(
        "Indian e-commerce and quick-commerce platforms (such as Blinkit, Swiggy Instamart, Zepto, and Myntra) acquire "
        "millions of customers via aggressive first-order discounts, free delivery vouchers, and cashback campaigns. "
        "However, a substantial proportion of discount-driven users stop transacting after their first one or two orders. "
        "This post-acquisition drop-off drives elevated Customer Acquisition Cost (CAC), higher reverse-logistics losses "
        "from cancelled Cash-on-Delivery (COD) orders, and eroding profitability.",
        body,
    ))
    story.append(Paragraph(
        "This capstone project delivers a unified, end-to-end analytics and planning platform that integrates: "
        "(1) a normalized SQL star-schema warehouse for monthly cohort retention and RFM segmentation, "
        "(2) Python machine learning models to score customer churn probability and diagnose operational delay/cancellation drivers, "
        "(3) Excel and SAP Analytics Cloud (SAC) dashboards with interactive retention campaign budget simulation, and "
        "(4) a Generative AI win-back playbook providing ready-to-deploy messaging for each high-risk segment.",
        body,
    ))

    story.append(Paragraph("Headline KPIs at a Glance", h2))
    kpi_tbl = [
        ["Metric", "Value", "Metric", "Value"],
        ["Total Customers", f"{kpi['total_customers']:,}", "Total Orders", f"{kpi['total_orders']:,}"],
        ["Total Gross GMV", f"INR {kpi['total_gmv_inr']/1e7:.2f} Cr", "Overall Churn Rate", f"{kpi['overall_churn_pct']:.1f}%"],
        ["Avg M1 Retention", f"{kpi['m1_avg_retention_pct']:.1f}%", "Avg M3 Retention", f"{kpi['m3_avg_retention_pct']:.1f}%"],
        ["COD Cancellation %", f"{kpi['cod_cancel_pct']:.1f}%", "UPI Cancellation %", f"{kpi['upi_cancel_pct']:.1f}%"],
        ["Delayed Order Cancel %", f"{kpi['delayed_cancel_pct']:.1f}%", "On-Time Cancel %", f"{kpi['ontime_cancel_pct']:.1f}%"],
        ["Plus Member Churn %", f"{kpi['plus_churn_pct']:.1f}%", "Non-Member Churn %", f"{kpi['non_plus_churn_pct']:.1f}%"],
        ["High-Risk Customers", f"{kpi['high_risk_customers']:,}", "Revenue at Risk", f"INR {kpi['revenue_at_risk_inr']/1e5:.1f} L"],
    ]
    story.append(make_table(kpi_tbl, [4.6 * cm, 3.9 * cm, 4.6 * cm, 3.9 * cm], header_bg=SAP_BLUE))
    story.append(Spacer(1, 0.4 * cm))

    # ---- SECTION 2: ARCHITECTURE & COURSE MAPPING ----
    story.append(Paragraph("2. End-to-End Architecture &amp; Course Alignment", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))
    arch_rows = [
        ["Pipeline Layer", "Implementation", "Completed Course Demonstrated"],
        ["Data Foundations & ETL", "Star schema (dim_customer, dim_product, fact_orders, fact_campaigns) across 12 Indian cities.", "Data Analytics Foundations; Designing Data Models in SAC"],
        ["SQL Warehouse", "SQLite DB (qcomm_churn.db), views vw_orders_enriched & vw_customer_360, cohort & NTILE RFM SQL.", "Databases & SQL for Data Science with Python"],
        ["Python Analytics & ML", "EDA, SLA/COD root cause, Logistic Regression vs. Random Forest churn scoring, 8 charts.", "Python for DS & AI; Data Analysis & Visualization with Python"],
        ["BI & Budget Planning", "6-tab Excel workbook + SAP Analytics Cloud Story, Manual Planning & Data Action guide.", "Excel for Data Analysis; Excel & Cognos; All 5 SAC Courses"],
        ["Generative AI Layer", "Segment-specific win-back campaign copy (WhatsApp, Push, Email) & Streamlit Q&A copilot.", "Generative AI: Enhance your Data Analytics Career"],
    ]
    story.append(make_table(arch_rows, [3.8 * cm, 7.6 * cm, 5.6 * cm]))
    story.append(PageBreak())

    # ---- SECTION 3: SQL COHORT & RFM ANALYTICS ----
    story.append(Paragraph("3. SQL Analytics: Monthly Cohort Retention &amp; RFM Segmentation", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))
    story.append(Paragraph(
        "Monthly cohort retention measures the percentage of customers acquired in a given signup month who return "
        "to place another order in subsequent months (M0–M6). Cohort tables are computed in SQL using self-joined CTEs "
        "and cohort-index month arithmetic over <i>vw_orders_enriched</i>.",
        body,
    ))
    add_img(story, "01_cohort_retention_heatmap.png",
            "Figure 1: Monthly Cohort Retention Heatmap (M0 to M6, %). Steep M0→M1 decay highlights post-discount drop-off.",
            width_cm=16.5, cap_style=cap)

    story.append(Paragraph("Cohort Retention Extract (First 8 Cohorts, %)", h2))
    c_cols = ["cohort_month", "cohort_users", "M0", "M1", "M2", "M3", "M4", "M5", "M6"]
    c_data = [["Cohort", "Users", "M0", "M1", "M2", "M3", "M4", "M5", "M6"]]
    for _, r in cohort.head(8).iterrows():
        row_vals = [str(r["cohort_month"]), f"{int(r['cohort_users']):,}"]
        for m in ["M0", "M1", "M2", "M3", "M4", "M5", "M6"]:
            row_vals.append("—" if pd.isna(r[m]) else f"{r[m]:.1f}%")
        c_data.append(row_vals)
    story.append(make_table(c_data, [2.4 * cm, 1.8 * cm] + [1.82 * cm] * 7))

    story.append(Paragraph("RFM Customer Segmentation (SQL NTILE Window Functions)", h2))
    rfm_data = [["RFM Segment", "Customers", "Avg Recency (d)", "Avg Orders", "Total Spend (INR)", "Avg LTV (INR)"]]
    for _, r in rfm.iterrows():
        rfm_data.append([
            str(r["rfm_segment"]),
            f"{int(r['customers']):,}",
            f"{r['avg_recency_days']:.1f}",
            f"{r['avg_orders']:.1f}",
            f"INR {r['total_spend_inr']:,.0f}",
            f"INR {r['avg_ltv_inr']:,.0f}",
        ])
    story.append(make_table(rfm_data, [4.6 * cm, 2.0 * cm, 2.5 * cm, 2.0 * cm, 3.1 * cm, 2.8 * cm]))
    story.append(PageBreak())

    # ---- SECTION 4: DIAGNOSTIC DRIVERS (CITY TIER, UPI vs COD, DELIVERY SLA) ----
    story.append(Paragraph("4. Operational &amp; Behavioral Churn Drivers", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))

    add_img(story, "02_churn_by_acquisition.png",
            "Figure 2: Churn Rate by Acquisition Channel. First-order discount ads exhibit markedly higher churn than Organic/Referral.",
            width_cm=15.5, cap_style=cap)

    story.append(Paragraph("Payment Method Comparison (UPI vs. COD vs. Card vs. Wallet)", h2))
    p_data = [["Payment Method", "Total Orders", "Cancel Rate %", "Avg Rating", "Net GMV (INR Lakhs)"]]
    for _, r in pay_df.iterrows():
        p_data.append([str(r["payment_method"]), f"{int(r['orders']):,}", f"{r['cancel_pct']:.1f}%",
                       f"{r['avg_rating']:.2f}", f"{r['gmv_lakhs']:.2f}"])
    story.append(make_table(p_data, [4.4 * cm, 3.0 * cm, 3.2 * cm, 2.8 * cm, 3.6 * cm]))
    story.append(Spacer(1, 0.3 * cm))

    add_img(story, "03_payment_city_cancellation.png",
            "Figure 3: Cancellation Rate by Payment Method × City Tier. COD cancellations consistently exceed UPI across every tier.",
            width_cm=15.8, cap_style=cap)

    story.append(Paragraph("City Tier Retention &amp; SLA Performance", h2))
    t_data = [["City Tier", "Customers", "Churn Rate %", "Avg Delay %", "COD Share %"]]
    for _, r in tier_df.iterrows():
        t_data.append([str(r["city_tier"]), f"{int(r['customers']):,}", f"{r['churn_pct']:.1f}%",
                       f"{r['delay_pct']:.1f}%", f"{r['cod_pct']:.1f}%"])
    story.append(make_table(t_data, [3.4 * cm, 3.4 * cm, 3.4 * cm, 3.4 * cm, 3.4 * cm]))
    story.append(PageBreak())

    add_img(story, "04_delivery_sla_impact.png",
            "Figure 4: Impact of Delivery Delay on Cancellation Rate and Customer Rating.",
            width_cm=15.8, cap_style=cap)
    add_img(story, "05_category_cancellations.png",
            "Figure 5: Cancellation & Return Rates by Product Category. Quick Electronics carries highest reverse-logistics risk.",
            width_cm=15.8, cap_style=cap)

    # ---- SECTION 5: ML CHURN PREDICTION MODEL ----
    story.append(Paragraph("5. Machine Learning Churn Prediction &amp; Feature Importance", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))
    story.append(Paragraph(
        "To avoid target leakage, churn models (75/25 stratified train-test split) exclude <i>recency_days</i> and raw "
        "order counts, relying exclusively on behavioral, acquisition, payment, and operational SLA features "
        "(e.g., first-order discount %, delay rate %, COD ratio, cancel rate, rating, complaints, and Plus membership).",
        body,
    ))

    m_data = [["Model", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]]
    for m_name, mm in kpi["model_metrics"].items():
        tag = f"{m_name} ★" if m_name == kpi["best_model"] else m_name
        m_data.append([tag, f"{mm['accuracy']:.3f}", f"{mm['precision']:.3f}",
                       f"{mm['recall']:.3f}", f"{mm['f1']:.3f}", f"{mm['roc_auc']:.3f}"])
    story.append(make_table(m_data, [4.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm]))
    story.append(Spacer(1, 0.3 * cm))

    add_img(story, "06_churn_model_roc_features.png",
            "Figure 6: ROC Curve comparison and top 10 Random Forest churn predictors.",
            width_cm=16.8, cap_style=cap)
    story.append(PageBreak())

    # ---- SECTION 6: SAC / EXCEL PLANNING & RISK SEGMENTS ----
    story.append(Paragraph("6. SAP Analytics Cloud (SAC) Story &amp; Retention Budget Planning", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))
    story.append(Paragraph(
        "Using <i>data/processed/sac_churn_planning_model.csv</i>, the SAC Planning Model enables marketers to drill down "
        "by <b>City Tier</b>, <b>Payment Method</b>, and <b>Win-Back Segment</b>, compare <b>Actual vs. Budget vs. Forecast</b> "
        "versions, apply <b>Manual Planning</b> (top-down spreading &amp; cell locking), and execute parameterized "
        "<b>Data Actions</b> to simulate retention incentives and expected ROI.",
        body,
    ))
    add_img(story, "07_winback_segments_risk.png",
            "Figure 7: Medium/High-Risk Customer Counts and Historical Revenue at Risk (INR Lakhs).",
            width_cm=16.6, cap_style=cap)
    add_img(story, "08_campaign_budget_roi.png",
            "Figure 8: Planned 2027 Retention Campaign Budget vs. Expected Revenue Saved (Blended ROI: "
            f"{kpi['campaign_roi_x']:.2f}x).",
            width_cm=16.2, cap_style=cap)

    # ---- SECTION 7: GENAI WIN-BACK CAMPAIGN PLAYBOOK ----
    story.append(PageBreak())
    story.append(Paragraph("7. Generative AI Personalized Win-Back Campaign Playbook", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))
    story.append(Paragraph(
        "Rather than sending generic discount blasts, Generative AI tailors offer mechanics, tone, and channel copy "
        "directly to each customer's diagnosed churn trigger:",
        body,
    ))
    playbook_items = [
        ("Delayed-Delivery Detractors — Offer: INR 100 Credit + 3 Free Priority Deliveries",
         "\"We owe you a faster run! Your last order missed our 15-min promise. We've added INR 100 instant credit "
         "+ 3 FREE Priority Deliveries to your wallet. Tap to give us another shot today!\""),
        ("COD Cancel-Prone — Offer: INR 60 Off First Prepaid UPI Order (min INR 299)",
         "\"Skip the cash hassle & save instantly! Pay with UPI on your next order above INR 299 and unlock INR 60 OFF "
         "+ zero handling fee. Smooth 10-min doorstep drop guaranteed.\""),
        ("At-Risk High-Value — Offer: Free 3-Month Plus Membership + INR 150 Voucher",
         "\"You're one of our favorite shoppers! We miss seeing you — here's a FREE 3-month Plus Pass (unlimited free "
         "delivery) + INR 150 off your next restock. Valid for 7 days.\""),
        ("Discount Hunters — Offer: 3-Order Weekly Essentials Streak (INR 200 Total Rewards)",
         "\"Turn your weekly essentials into bigger savings! Complete a 3-order streak this fortnight to unlock INR 200 "
         "in total rewards on milk, veggies & snacks. Start with INR 40 OFF today.\""),
        ("Hibernating Regulars — Offer: INR 50 Welcome-Back Pantry Coupon",
         "\"Running low on milk, veggies, or coffee? Fresh stock is 12 mins away! Enjoy INR 50 OFF your welcome-back "
         "basket (min INR 249). Tap to reorder your favorites in 1 click.\""),
    ]
    for title_line, msg in playbook_items:
        story.append(Paragraph(f"<b>{title_line}</b>", h2))
        story.append(Paragraph(msg, quote))

    # ---- SECTION 8: RECOMMENDATIONS & CONCLUSION ----
    story.append(Paragraph("8. Strategic Recommendations &amp; Implementation Roadmap", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=8))
    recs = [
        "<b>1. Replace Flat Acquisition Discounts with Streak Rewards:</b> Restructure first-order promos into a 3-order fortnightly streak to break the post-M0 discount cliff.",
        "<b>2. Drive UPI Adoption in Tier 2 &amp; Tier 3 Cities:</b> Deploy prepaid cashback nudges (INR 40–60) at checkout to reduce COD cancellation drag and reverse-logistics cost.",
        "<b>3. Automate Real-Time SLA Recovery:</b> Trigger instant wallet credits when dark-store deliveries exceed promised SLA by >10 minutes, stopping detractors from churning.",
        f"<b>4. Scale Plus Membership Conversions:</b> Plus members churn at just <b>{kpi['plus_churn_pct']:.1f}%</b> versus <b>{kpi['non_plus_churn_pct']:.1f}%</b> for non-members — offer 30-day trials after Order #2.",
        "<b>5. Institutionalize SAC Rolling Retention Planning:</b> Refresh cohort retention and ML churn scores monthly, reallocating campaign budgets via SAC Data Actions toward the highest-ROI segments.",
    ]
    for r in recs:
        story.append(Paragraph(r, bullet))

    story.append(Spacer(1, 0.35 * cm))
    story.append(Paragraph("9. Deliverables Summary", h1))
    story.append(HRFlowable(width="100%", thickness=1, color=SAP_BLUE, spaceAfter=6))
    deliv = [
        ["Deliverable", "File Location", "Purpose"],
        ["Upload File 1 (PPTX)", "submission/Project_File1_Presentation.pptx", "14-slide executive presentation deck"],
        ["Upload File 2 (PDF)", "submission/Project_File2_Capstone_Report.pdf", "Formal capstone technical & business report"],
        ["SQLite Warehouse & SQL", "data/processed/qcomm_churn.db + sql/*.sql", "Star schema, cohort retention & RFM queries"],
        ["Excel Budget Simulator", "outputs/QuickCommerce_Churn_Workbook.xlsx", "Interactive formulas, heatmaps & ROI model"],
        ["SAC Import CSV & Guide", "data/processed/sac_churn_planning_model.csv", "Ready-to-import SAP Analytics Cloud plan + guide"],
        ["Streamlit Live App", "app/dashboard.py", "Interactive dashboard & GenAI copilot twin"],
    ]
    story.append(make_table(deliv, [4.2 * cm, 6.8 * cm, 6.0 * cm], header_bg=TEAL))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    size_mb = OUT_PATH.stat().st_size / (1024 * 1024)
    print(f"  Saved PDF Report ({size_mb:.2f} MB) -> {OUT_PATH}")


if __name__ == "__main__":
    main()
