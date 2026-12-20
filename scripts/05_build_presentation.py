"""
05_build_presentation.py
------------------------
Generates UPLOAD FILE 1 (submission/Project_File1_Presentation.pptx):
a modern 14-slide executive Capstone Presentation Deck (< 30 MB).
"""

from pathlib import Path
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parent.parent
CHART_DIR = ROOT / "outputs" / "charts"
KPI_PATH = ROOT / "data" / "processed" / "kpi_summary.json"
SUB_DIR = ROOT / "submission"
SUB_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = SUB_DIR / "Project_File1_Presentation.pptx"

NAVY = RGBColor(10, 42, 67)
SAP_BLUE = RGBColor(0, 112, 242)
TEAL = RGBColor(0, 163, 166)
AMBER = RGBColor(233, 115, 12)
RED = RGBColor(198, 40, 40)
GREEN = RGBColor(27, 127, 75)
PURPLE = RGBColor(108, 92, 231)
SLATE = RGBColor(91, 115, 139)
LIGHT_BG = RGBColor(244, 247, 251)
WHITE = RGBColor(255, 255, 255)


def add_chrome(slide, title: str, subtitle: str = "", page_num: int = 1):
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.12))
    top_bar.fill.solid(); top_bar.fill.fore_color.rgb = SAP_BLUE; top_bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.26), Inches(12.1), Inches(0.88))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title; p.font.size = Pt(25); p.font.bold = True; p.font.color.rgb = NAVY
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle; p2.font.size = Pt(12); p2.font.color.rgb = SLATE

    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(11.3), Inches(0.32))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "Indian Quick-Commerce Churn & Retention Dashboard  |  Submitted By: Ruchi Prajapati / Harsh Tandel"
    fp.font.size = Pt(9); fp.font.color.rgb = SLATE

    pn = slide.shapes.add_textbox(Inches(12.1), Inches(7.05), Inches(0.7), Inches(0.32))
    pp = pn.text_frame.paragraphs[0]
    pp.text = f"{page_num} / 14"; pp.font.size = Pt(9); pp.font.color.rgb = SLATE; pp.alignment = PP_ALIGN.RIGHT


def add_bullets(slide, items, left=0.65, top=1.45, width=11.9, height=5.2, size=15):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(size); p.font.color.rgb = NAVY; p.space_after = Pt(12)


def add_kpi_card(slide, left, top, w, h, label, value, sub="", accent=SAP_BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    card.fill.solid(); card.fill.fore_color.rgb = LIGHT_BG
    card.line.color.rgb = RGBColor(210, 220, 232)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(0.09))
    strip.fill.solid(); strip.fill.fore_color.rgb = accent; strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.14), Inches(top + 0.24), Inches(w - 0.28), Inches(h - 0.28))
    tf = tb.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = label; p1.font.size = Pt(11); p1.font.color.rgb = SLATE; p1.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = value; p2.font.size = Pt(25); p2.font.bold = True; p2.font.color.rgb = NAVY
    p2.alignment = PP_ALIGN.CENTER; p2.space_before = Pt(6)
    if sub:
        p3 = tf.add_paragraph(); p3.text = sub; p3.font.size = Pt(10); p3.font.color.rgb = accent
        p3.alignment = PP_ALIGN.CENTER; p3.space_before = Pt(4)


def main():
    print("Building Upload File 1 (PPTX Presentation)...")
    kpi = json.loads(KPI_PATH.read_text(encoding="utf-8"))
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Cover
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(6.9), Inches(13.333), Inches(0.6))
    bar.fill.solid(); bar.fill.fore_color.rgb = SAP_BLUE; bar.line.fill.background()

    tb = s.shapes.add_textbox(Inches(0.85), Inches(1.85), Inches(11.6), Inches(3.2))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "SAP E2E CAPSTONE PROJECT"; p0.font.size = Pt(13); p0.font.bold = True; p0.font.color.rgb = RGBColor(125, 195, 255)
    p1 = tf.add_paragraph()
    p1.text = "Indian E-Commerce & Quick-Commerce\nCustomer Churn & Retention Dashboard"
    p1.font.size = Pt(38); p1.font.bold = True; p1.font.color.rgb = WHITE; p1.space_before = Pt(14)
    p2 = tf.add_paragraph()
    p2.text = "SQL Cohorts & RFM  •  Python Churn ML  •  Excel & SAP Analytics Cloud Planning  •  GenAI Win-Back Copy"
    p2.font.size = Pt(16); p2.font.color.rgb = RGBColor(190, 220, 255); p2.space_before = Pt(20)
    p3 = tf.add_paragraph()
    p3.text = "Submitted By: Ruchi Prajapati / Harsh Tandel"
    p3.font.size = Pt(18); p3.font.bold = True; p3.font.color.rgb = WHITE; p3.space_before = Pt(32)

    ft = s.shapes.add_textbox(Inches(0.85), Inches(7.02), Inches(11.6), Inches(0.38))
    ft.text_frame.paragraphs[0].text = "Modeled on Blinkit / Swiggy Instamart / Zepto / Myntra Operations  |  June 2025 – November 2026"
    ft.text_frame.paragraphs[0].font.size = Pt(12); ft.text_frame.paragraphs[0].font.color.rgb = WHITE

    # Slide 2: Problem Statement & Objectives
    s = prs.slides.add_slide(blank)
    add_chrome(s, "Business Problem & Objectives", "Tackling post-discount customer drop-off in Indian quick-commerce", 2)
    add_bullets(s, [
        "The Problem: Platforms spend heavily on first-order discounts & cashback, yet lose a high share of buyers after 1–2 orders.",
        "Operational Blind Spots: Late deliveries (>5m past SLA), Cash-on-Delivery (COD) cancellations, and weak category stickiness silently drive churn.",
        "Objective 1 (SQL): Quantify retention decay with monthly cohort tables (M0–M6) and RFM segmentation.",
        "Objective 2 (Python ML): Predict churn probability per customer and uncover key cancellation/delivery drivers.",
        "Objective 3 (SAC / Excel): Drill down by City Tier & UPI vs. COD, and simulate retention campaign budgets & ROI.",
        "Objective 4 (GenAI): Automate personalized WhatsApp, Push & Email win-back copy for each high-risk segment.",
    ], size=15)

    # Slide 3: End-to-End Architecture
    s = prs.slides.add_slide(blank)
    add_chrome(s, "End-to-End Solution Architecture", "Directly maps every completed IBM Data Analyst & SAP Analytics Cloud course", 3)
    blocks = [
        ("1. Data Layer", f"{kpi['total_customers']:,} Customers\n{kpi['total_orders']:,} Orders\nTier 1/2/3 Cities", NAVY),
        ("2. SQL Warehouse", "Star Schema DB\nCohort Retention\nRFM Window SQL", SAP_BLUE),
        ("3. Python & ML", "EDA + SLA Drivers\nLogReg & RF Churn\nRisk Scoring", TEAL),
        ("4. Excel & SAC", "Retention Story\nCity × UPI/COD\nBudget Simulator", AMBER),
        ("5. GenAI Layer", "5 High-Risk Segs\nWhatsApp / Email\nWin-Back Copy", PURPLE),
    ]
    for i, (h, b, c) in enumerate(blocks):
        x = 0.55 + i * 2.5
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.1), Inches(2.28), Inches(2.9))
        box.fill.solid(); box.fill.fore_color.rgb = c; box.line.fill.background()
        tb = s.shapes.add_textbox(Inches(x + 0.14), Inches(2.45), Inches(2.0), Inches(2.2))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = h; p.font.size = Pt(16); p.font.bold = True; p.font.color.rgb = WHITE; p.alignment = PP_ALIGN.CENTER
        p2 = tf.add_paragraph(); p2.text = b; p2.font.size = Pt(12); p2.font.color.rgb = WHITE; p2.alignment = PP_ALIGN.CENTER; p2.space_before = Pt(18)

    add_bullets(s, [
        "12 Indian cities (Mumbai, Bengaluru, Delhi NCR, Hyderabad, Pune, Ahmedabad, Jaipur, Kochi, Indore, Lucknow, Surat, Nagpur) across 7 categories.",
    ], top=5.55, size=14)

    # Slide 4: Executive KPI Snapshot
    s = prs.slides.add_slide(blank)
    add_chrome(s, "Executive KPI Snapshot", "Platform health summary across 18 months of order activity", 4)
    add_kpi_card(s, 0.6, 1.75, 2.85, 1.75, "Total Customers", f"{kpi['total_customers']:,}", "Tier 1 / 2 / 3 India", SAP_BLUE)
    add_kpi_card(s, 3.7, 1.75, 2.85, 1.75, "Total GMV (₹)", f"₹{kpi['total_gmv_inr']/1e7:.2f} Cr", f"{kpi['total_orders']:,} orders", TEAL)
    add_kpi_card(s, 6.8, 1.75, 2.85, 1.75, "Overall Churn Rate", f"{kpi['overall_churn_pct']:.1f}%", "Inactive ≥ 60 days", RED)
    add_kpi_card(s, 9.9, 1.75, 2.85, 1.75, "Avg M1 Retention", f"{kpi['m1_avg_retention_pct']:.1f}%", f"M3: {kpi['m3_avg_retention_pct']:.1f}%", AMBER)

    add_kpi_card(s, 0.6, 4.0, 2.85, 1.75, "COD vs UPI Cancel", f"{kpi['cod_cancel_pct']:.1f}%", f"vs {kpi['upi_cancel_pct']:.1f}% on UPI", RED)
    add_kpi_card(s, 3.7, 4.0, 2.85, 1.75, "Delayed Order Cancel", f"{kpi['delayed_cancel_pct']:.1f}%", f"vs {kpi['ontime_cancel_pct']:.1f}% on-time", AMBER)
    add_kpi_card(s, 6.8, 4.0, 2.85, 1.75, "Best ML Model AUC", f"{kpi['model_metrics'][kpi['best_model']]['roc_auc']:.3f}", kpi['best_model'], GREEN)
    add_kpi_card(s, 9.9, 4.0, 2.85, 1.75, "2027 Campaign ROI", f"{kpi['campaign_roi_x']:.2f}×", f"₹{kpi['campaign_saved_inr']/1e5:.1f}L saved", PURPLE)

    # Slides 5–11: Visual Insights (7 charts!)
    chart_slides = [
        ("Monthly Cohort Retention Heatmap (SQL Output)",
         f"Sharp post-M0 drop-off: average M1 retention is {kpi['m1_avg_retention_pct']:.1f}% and stabilizes around {kpi['m3_avg_retention_pct']:.1f}% by M3",
         "01_cohort_retention_heatmap.png", 5),
        ("Churn Rate by Acquisition Channel",
         f"First-Order Discount Ads churn at {kpi['discount_acq_churn_pct']:.1f}% vs. {kpi['organic_acq_churn_pct']:.1f}% for Organic Search — proving discount-only traps",
         "02_churn_by_acquisition.png", 6),
        ("Payment Method × City Tier Cancellation Rates",
         f"COD drives {kpi['cod_cancel_pct']:.1f}% cancellations vs. {kpi['upi_cancel_pct']:.1f}% for UPI — steepest gap appears in Tier 2 & Tier 3 cities",
         "03_payment_city_cancellation.png", 7),
        ("Delivery SLA Delay Impact on Cancellations & Rating",
         f"Orders delayed >5 min cancel at {kpi['delayed_cancel_pct']:.1f}% (vs. {kpi['ontime_cancel_pct']:.1f}% on-time) and suffer severe rating erosion",
         "04_delivery_sla_impact.png", 8),
        ("Category-Level Cancellation & Return Triggers",
         "Quick Electronics & Fresh Produce experience higher reverse-logistics risk than repeat staples like Dairy & Bakery",
         "05_category_cancellations.png", 9),
        ("ML Churn Prediction — ROC Curve & Top Risk Drivers",
         f"Best model: {kpi['best_model']} (ROC-AUC = {kpi['model_metrics'][kpi['best_model']]['roc_auc']:.3f}, no recency leakage)",
         "06_churn_model_roc_features.png", 10),
        ("High-Risk Win-Back Segments & Revenue at Risk (₹)",
         f"₹{kpi['revenue_at_risk_inr']/1e5:.1f} Lakhs in historical revenue sits inside Medium/High-Risk customer segments",
         "07_winback_segments_risk.png", 11),
    ]
    for title, sub, fn, pnum in chart_slides:
        s = prs.slides.add_slide(blank)
        add_chrome(s, title, sub, pnum)
        p = CHART_DIR / fn
        if p.exists():
            s.shapes.add_picture(str(p), Inches(0.85), Inches(1.38), width=Inches(11.6))

    # Slide 12: SAC / Excel Retention Budget Planning
    s = prs.slides.add_slide(blank)
    add_chrome(s, "Retention Campaign Budget & ROI Simulation (SAC Plan)",
               f"Total Budget: ₹{kpi['campaign_budget_inr']/1e5:.1f}L  |  Expected Revenue Saved: ₹{kpi['campaign_saved_inr']/1e5:.1f}L  |  Blended ROI: {kpi['campaign_roi_x']:.2f}×", 12)
    p8 = CHART_DIR / "08_campaign_budget_roi.png"
    if p8.exists():
        s.shapes.add_picture(str(p8), Inches(0.95), Inches(1.42), width=Inches(11.4))

    # Slide 13: GenAI Personalized Win-Back Campaigns
    s = prs.slides.add_slide(blank)
    add_chrome(s, "GenAI Win-Back Campaign Copy (By Risk Segment)", "Automated, context-aware messaging ready for WhatsApp, Push & Email", 13)
    cards = [
        ("Delayed-Delivery Detractors", "₹100 Credit + 3 Free Express Drops",
         "“We owe you a faster run! Your last order missed our 15-min promise. Grab ₹100 instant credit + 3 FREE Priority deliveries today.”", RED),
        ("COD Cancel-Prone", "₹60 Off First Prepaid UPI Order",
         "“Skip the cash hassle! Pay with UPI on orders ₹299+ and unlock ₹60 OFF + zero handling fee. Smooth doorstep drop guaranteed.”", AMBER),
        ("At-Risk High-Value", "Free 3-Month Plus Pass + ₹150",
         "“We miss our VIP shopper! Enjoy a FREE 3-month Plus Pass (unlimited free delivery) + ₹150 off your next restock.”", PURPLE),
        ("Discount Hunters", "3-Order Streak (₹200 Total Reward)",
         "“Unlock ₹200 in rewards! Complete 3 quick orders in 14 days on milk, veggies & snacks. Start with ₹40 OFF today.”", TEAL),
    ]
    positions = [(0.65, 1.55), (6.8, 1.55), (0.65, 4.25), (6.8, 4.25)]
    for (seg, offer, copy, col), (lx, ty) in zip(cards, positions):
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lx), Inches(ty), Inches(5.85), Inches(2.3))
        card.fill.solid(); card.fill.fore_color.rgb = LIGHT_BG; card.line.color.rgb = RGBColor(210, 220, 232)
        st_bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(lx), Inches(ty), Inches(5.85), Inches(0.45))
        st_bar.fill.solid(); st_bar.fill.fore_color.rgb = col; st_bar.line.fill.background()
        htb = s.shapes.add_textbox(Inches(lx + 0.16), Inches(ty + 0.06), Inches(5.5), Inches(0.36))
        hp = htb.text_frame.paragraphs[0]; hp.text = f"{seg}  •  {offer}"; hp.font.size = Pt(12); hp.font.bold = True; hp.font.color.rgb = WHITE
        ctb = s.shapes.add_textbox(Inches(lx + 0.2), Inches(ty + 0.65), Inches(5.45), Inches(1.5))
        ctf = ctb.text_frame; ctf.word_wrap = True
        cp = ctf.paragraphs[0]; cp.text = copy; cp.font.size = Pt(13); cp.font.italic = True; cp.font.color.rgb = NAVY

    # Slide 14: Strategic Recommendations & Impact
    s = prs.slides.add_slide(blank)
    add_chrome(s, "Strategic Recommendations & Next Steps", "Turning insights into measurable retention uplift", 14)
    add_bullets(s, [
        "1. Replace Flat Discounts with Streak Rewards: Shift first-order ad spend to 3-order streaks to lift M1/M3 retention.",
        "2. Incentivize UPI Over COD in Tier 2/3: Offer ₹40–₹60 prepaid nudges to cut COD cancellation leakage sharply.",
        "3. Automate SLA Breach Recovery: Trigger instant ₹100 wallet credit & apology push when delivery exceeds SLA by >10 mins.",
        f"4. Expand Plus Membership: Plus members churn at only {kpi['plus_churn_pct']:.1f}% vs. {kpi['non_plus_churn_pct']:.1f}% for non-members.",
        "5. Operationalize SAC Rolling Planning: Re-run Data Actions quarterly to reallocate retention budgets toward highest-ROI segments.",
        "6. Live Deliverables Built: SQL Star Schema, Python ML Notebook, Excel Simulator, SAC Build Guide, GenAI Playbook & Streamlit App.",
    ], size=15)

    prs.save(OUT_PATH)
    size_mb = OUT_PATH.stat().st_size / (1024 * 1024)
    print(f"  Saved PPTX ({len(prs.slides)} slides, {size_mb:.2f} MB) -> {OUT_PATH}")


if __name__ == "__main__":
    main()
