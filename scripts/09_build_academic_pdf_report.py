"""
09_build_academic_pdf_report.py
-------------------------------
Builds the full academic-format Capstone Project Report matching the user's
exact university Table of Contents format:
  Front Matter (Roman numerals i..vii):
    Cover Page, Certificate (i), Declaration (ii), Acknowledgement (iii),
    Abstract (iv), List of Tables (v), List of Figures (vi), Table of Contents (vii)
  Main Body (Arabic numerals 1..N):
    Chapter 1: Introduction (1.1 - 1.4)
    Chapter 2: Literature Survey (2.1 - 2.3)
    Chapter 3: Tools and Technologies Used (3.1 - 3.3)
    Chapter 4: System Analysis and Design (4.1 - 4.7)
    Chapter 5: Implementation (5.1 - 5.3)
    Chapter 6: Results and Discussion (6.1 - 6.4)
    Chapter 7: Conclusion
    Chapter 8: Future Scope
    References / Bibliography

Uses a TRUE TWO-PASS ReportLab build so every single page number in the
Table of Contents, List of Tables, and List of Figures matches the exact
actual rendered page!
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
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table,
    TableStyle, PageBreak, NextPageTemplate, HRFlowable, Preformatted, Flowable
)

ROOT = Path(__file__).resolve().parent.parent
PROC_DIR = ROOT / "data" / "processed"
CHART_DIR = ROOT / "outputs" / "charts"
DIAG_DIR = ROOT / "outputs" / "diagrams"
DB_PATH = PROC_DIR / "qcomm_churn.db"
KPI_PATH = PROC_DIR / "kpi_summary.json"
OUT_PATH = ROOT / "submission" / "Project_File2_Capstone_Report.pdf"

NAVY = colors.HexColor("#0A2A43")
SAP_BLUE = colors.HexColor("#0070F2")
TEAL = colors.HexColor("#00A3A6")
LIGHT_BG = colors.HexColor("#F2F6FA")
TOC_HDR = colors.HexColor("#D9E2F3")
BORDER_C = colors.HexColor("#94A3B8")
SLATE = colors.HexColor("#5B738B")

ROMAN = {1: "i", 2: "ii", 3: "iii", 4: "iv", 5: "v", 6: "vi", 7: "vii", 8: "viii", 9: "ix", 10: "x"}


class Marker(Flowable):
    """Zero-height marker that records the exact logical page label during pass 1."""
    def __init__(self, key: str, kind: str = "toc", label: str = ""):
        super().__init__()
        self.key = key
        self.kind = kind
        self.label = label
        self.width = 0
        self.height = 0

    def draw(self):
        pass


class ReportDoc(BaseDocTemplate):
    def __init__(self, filename, collector=None, **kw):
        super().__init__(filename, **kw)
        self.collector = collector if collector is not None else {}
        self.main_start_page = None

        frame = Frame(2.0 * cm, 1.9 * cm, A4[0] - 4.0 * cm, A4[1] - 3.8 * cm, id="normal")
        cover_frame = Frame(1.8 * cm, 1.5 * cm, A4[0] - 3.6 * cm, A4[1] - 2.8 * cm, id="cover")

        self.addPageTemplates([
            PageTemplate(id="Cover", frames=[cover_frame], onPage=self._draw_cover),
            PageTemplate(id="Front", frames=[frame], onPage=self._draw_front),
            PageTemplate(id="Main", frames=[frame], onPage=self._draw_main),
        ])

    def _draw_cover(self, canvas, doc):
        w, h = A4
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, h - 13.8 * cm, w, 13.8 * cm, fill=1, stroke=0)
        canvas.setFillColor(SAP_BLUE)
        canvas.rect(0, h - 14.35 * cm, w, 0.55 * cm, fill=1, stroke=0)
        canvas.restoreState()

    def _draw_front(self, canvas, doc):
        w, h = A4
        canvas.saveState()
        roman_idx = doc.page - 1  # Cover is page 1; Certificate is i
        pg_lbl = ROMAN.get(roman_idx, str(roman_idx))
        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.setLineWidth(0.7)
        canvas.line(2.0 * cm, 1.45 * cm, w - 2.0 * cm, 1.45 * cm)
        canvas.setFillColor(SLATE)
        canvas.setFont("Helvetica", 9)
        canvas.drawCentredString(w / 2, 0.95 * cm, pg_lbl)
        canvas.restoreState()

    def _draw_main(self, canvas, doc):
        if self.main_start_page is None:
            self.main_start_page = doc.page
        w, h = A4
        arabic = doc.page - self.main_start_page + 1
        canvas.saveState()
        canvas.setStrokeColor(SAP_BLUE)
        canvas.setLineWidth(1.0)
        canvas.line(2.0 * cm, h - 1.5 * cm, w - 2.0 * cm, h - 1.5 * cm)
        canvas.setFillColor(SLATE)
        canvas.setFont("Helvetica", 8)
        canvas.drawString(2.0 * cm, h - 1.3 * cm, "Indian E-Commerce / Quick-Commerce Customer Churn & Retention Dashboard")
        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.setLineWidth(0.6)
        canvas.line(2.0 * cm, 1.45 * cm, w - 2.0 * cm, 1.45 * cm)
        canvas.drawString(2.0 * cm, 0.95 * cm, "Submitted By: Ruchi Prajapati / Harsh Tandel")
        canvas.setFont("Helvetica-Bold", 8.5)
        canvas.setFillColor(NAVY)
        canvas.drawRightString(w - 2.0 * cm, 0.95 * cm, str(arabic))
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Marker):
            if self.pageTemplate.id == "Front":
                lbl = ROMAN.get(self.page - 1, str(self.page - 1))
            elif self.pageTemplate.id == "Main":
                if self.main_start_page is None:
                    self.main_start_page = self.page
                lbl = str(self.page - self.main_start_page + 1)
            else:
                lbl = ""
            self.collector[flowable.key] = lbl


def styled_table(data, widths, hdr_bg=NAVY, align_left_cols=(0,)):
    t = Table(data, colWidths=widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), hdr_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("FONTSIZE", (0, 1), (-1, -1), 8.0),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.45, BORDER_C),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]
    for c in align_left_cols:
        cmds.append(("ALIGN", (c, 1), (c, -1), "LEFT"))
    t.setStyle(TableStyle(cmds))
    return t


def build_styles():
    base = getSampleStyleSheet()
    return {
        "ctag": ParagraphStyle("ctag", fontName="Helvetica-Bold", fontSize=11, textColor=colors.HexColor("#7FC3FF"), spaceAfter=12),
        "ctitle": ParagraphStyle("ctitle", fontName="Helvetica-Bold", fontSize=26, leading=32, textColor=colors.white, spaceAfter=14),
        "csub": ParagraphStyle("csub", fontName="Helvetica", fontSize=12, leading=17, textColor=colors.HexColor("#DCEBFF")),
        "front_h": ParagraphStyle("fh", fontName="Times-Bold", fontSize=16, alignment=TA_CENTER, textColor=NAVY, spaceAfter=14),
        "ch": ParagraphStyle("ch", fontName="Helvetica-Bold", fontSize=15, textColor=NAVY, spaceBefore=6, spaceAfter=6),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, textColor=SAP_BLUE, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.6, leading=14.2, alignment=TA_JUSTIFY, spaceAfter=6, textColor=colors.HexColor("#1F2933")),
        "bul": ParagraphStyle("bul", fontName="Helvetica", fontSize=9.5, leading=13.5, leftIndent=14, spaceAfter=4, textColor=colors.HexColor("#1F2933")),
        "cap": ParagraphStyle("cap", fontName="Helvetica-Oblique", fontSize=8.2, alignment=TA_CENTER, textColor=SLATE, spaceBefore=3, spaceAfter=8),
        "code": ParagraphStyle("code", fontName="Courier", fontSize=7.4, leading=9.8, backColor=LIGHT_BG, borderPadding=6, borderColor=BORDER_C, borderWidth=0.5, spaceAfter=8),
        "quote": ParagraphStyle("qt", fontName="Helvetica-Oblique", fontSize=8.8, leading=12.6, leftIndent=12, rightIndent=8, backColor=LIGHT_BG, borderPadding=6, textColor=NAVY, spaceAfter=7),
        "center": ParagraphStyle("ctr", fontName="Helvetica", fontSize=9.8, leading=14.5, alignment=TA_CENTER, spaceAfter=8),
    }


def add_figure(story, path: Path, caption: str, fig_key: str, width_cm: float, S):
    if not path.exists():
        return
    img = Image(str(path))
    aspect = img.imageHeight / float(img.imageWidth)
    img.drawWidth = width_cm * cm
    img.drawHeight = width_cm * aspect * cm
    story.append(Marker(fig_key, "fig"))
    story.append(img)
    story.append(Paragraph(caption, S["cap"]))


def build_story(pages_map: dict, kpi: dict, cohort: pd.DataFrame, rfm: pd.DataFrame, pay_df: pd.DataFrame, tier_df: pd.DataFrame, cat_df: pd.DataFrame, S):
    story = []
    pg = lambda k: pages_map.get(k, "—")

    # ==========================================================
    # COVER PAGE
    # ==========================================================
    story.append(Spacer(1, 2.0 * cm))
    story.append(Paragraph("SAP E2E CAPSTONE PROJECT REPORT", S["ctag"]))
    story.append(Paragraph("Indian E-Commerce &amp; Quick-Commerce<br/>Customer Churn &amp; Retention Dashboard", S["ctitle"]))
    story.append(Paragraph(
        "End-to-End Analytics, Machine Learning, Campaign Budget Planning &amp; Generative AI Solution<br/>"
        "SQL Cohorts &amp; RFM  •  Python Churn ML  •  Excel &amp; SAP Analytics Cloud  •  GenAI Win-Back Playbook",
        S["csub"],
    ))
    # Jump cleanly below the 14.35 cm navy/blue cover banner
    story.append(Spacer(1, 6.2 * cm))
    meta = [
        ["Submitted By", "Ruchi Prajapati / Harsh Tandel"],
        ["Project Title", "Indian E-Commerce & Quick-Commerce Customer Churn & Retention Dashboard"],
        ["Program Track", "Analytics Track"],
    ]
    mt = Table(meta, colWidths=[4.2 * cm, 12.8 * cm])
    mt.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.8),
        ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, BORDER_C),
        ("TOPPADDING", (0, 0), (-1, -1), 5.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
    ]))
    story.append(mt)

    # ==========================================================
    # FRONT MATTER: TABLE OF CONTENTS ONLY (Pages i-vi removed per request)
    # ==========================================================
    story.append(NextPageTemplate("Front"))
    story.append(PageBreak())

    story.append(Marker("fm_toc"))
    story.append(Paragraph("TABLE OF CONTENTS", S["front_h"]))
    toc_rows = [
        ["Sr. No.", "Contents", "Page No."],
        ["1", "Chapter 1: Introduction", pg("ch1")],
        ["", "    1.1 Project Overview", pg("s1_1")],
        ["", "    1.2 Problem Statement", pg("s1_2")],
        ["", "    1.3 Objectives", pg("s1_3")],
        ["", "    1.4 Scope of the Project", pg("s1_4")],
        ["2", "Chapter 2: Literature Survey", pg("ch2")],
        ["", "    2.1 Introduction", pg("s2_1")],
        ["", "    2.2 Review of Existing Systems", pg("s2_2")],
        ["", "    2.3 Proposed System", pg("s2_3")],
        ["3", "Chapter 3: Tools and Technologies Used", pg("ch3")],
        ["", "    3.1 Software Used", pg("s3_1")],
        ["", "    3.2 Hardware Used", pg("s3_2")],
        ["", "    3.3 Programming Languages / Frameworks", pg("s3_3")],
        ["4", "Chapter 4: System Analysis and Design", pg("ch4")],
        ["", "    4.1 Problem Definition", pg("s4_1")],
        ["", "    4.2 Functional and Non-Functional Requirements", pg("s4_2")],
        ["", "    4.3 Feasibility Study", pg("s4_3")],
        ["", "    4.4 System Architecture", pg("s4_4")],
        ["", "    4.5 UML Diagrams", pg("s4_5")],
        ["", "    4.6 Database Design", pg("s4_6")],
        ["", "    4.7 Flowcharts / Algorithms", pg("s4_7")],
        ["5", "Chapter 5: Implementation", pg("ch5")],
        ["", "    5.1 Modules Description", pg("s5_1")],
        ["", "    5.2 Source Code Snippets", pg("s5_2")],
        ["", "    5.3 Screenshots", pg("s5_3")],
        ["6", "Chapter 6: Results and Discussion", pg("ch6")],
        ["", "    6.1 Testing Methodology", pg("s6_1")],
        ["", "    6.2 Observations", pg("s6_2")],
        ["", "    6.3 Results Summary", pg("s6_3")],
        ["", "    6.4 Discussion", pg("s6_4")],
        ["7", "Chapter 7: Conclusion", pg("ch7")],
        ["8", "Chapter 8: Future Scope", pg("ch8")],
    ]
    toc_tbl = Table(toc_rows, colWidths=[1.8 * cm, 12.8 * cm, 2.2 * cm], repeatRows=1)
    bold_rows = {1, 6, 10, 14, 22, 26, 31, 32}
    tcmds = [
        ("BACKGROUND", (0, 0), (-1, 0), TOC_HDR),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9.5),
        ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
        ("FONTSIZE", (0, 1), (-1, -1), 8.6),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (2, 0), (2, -1), "CENTER"),
        ("ALIGN", (1, 1), (1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
    ]
    for r in bold_rows:
        tcmds.append(("FONTNAME", (0, r), (-1, r), "Times-Bold"))
    toc_tbl.setStyle(TableStyle(tcmds))
    story.append(toc_tbl)

    # ==========================================================
    # MAIN CHAPTERS (Arabic numerals starting at 1)
    # ==========================================================
    story.append(NextPageTemplate("Main"))
    story.append(PageBreak())

    # ---- CHAPTER 1: INTRODUCTION ----
    story.append(Marker("ch1"))
    story.append(Paragraph("Chapter 1: Introduction", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))

    story.append(Marker("s1_1"))
    story.append(Paragraph("1.1 Project Overview", S["h2"]))
    story.append(Paragraph(
        "India's quick-commerce and e-commerce sector has reshaped urban retail through 10–30 minute delivery promises "
        "powered by hyperlocal dark stores. Platforms such as <b>Blinkit, Swiggy Instamart, Zepto, and Myntra</b> compete "
        "intensely to capture share of wallet using steep first-order discounts, free delivery passes, and cashback offers. "
        "However, sustainable unit economics depend not on first-time acquisition volume, but on <b>repeat purchase retention</b>. "
        "This capstone project delivers a unified, end-to-end <b>Customer Churn Prediction, Retention Analytics, and "
        "Campaign Planning Dashboard</b> combining SQL, Python Machine Learning, Excel, SAP Analytics Cloud (SAC), and Generative AI.",
        S["body"],
    ))

    story.append(Marker("s1_2"))
    story.append(Paragraph("1.2 Problem Statement", S["h2"]))
    story.append(Paragraph(
        "Platforms face sharp post-acquisition drop-off after initial discount-driven orders, compounded by three operational blind spots: "
        "(i) lack of cohort-level visibility into when discount hunters churn compared with organic/referral customers, "
        "(ii) significantly higher cancellation and return rates on Cash-on-Delivery (COD) orders versus UPI and on deliveries "
        "exceeding promised SLA timelines, and (iii) uniform, untargeted retention budgets that fail to prioritize high-value, "
        "at-risk segments with measurable ROI.",
        S["body"],
    ))

    story.append(Marker("s1_3"))
    story.append(Paragraph("1.3 Objectives", S["h2"]))
    for b in [
        "Build a normalized SQL star-schema warehouse to compute monthly cohort retention (M0–M6) and RFM segments.",
        "Train leakage-free Python ML models to score customer churn probability and rank operational/payment risk drivers.",
        "Design interactive Excel and SAP Analytics Cloud (SAC) dashboards with drill-downs by City Tier, Payment Method (UPI vs. COD), and Segment.",
        "Develop a driver-based retention campaign budget simulator to forecast retained users, revenue saved (INR), and ROI.",
        "Generate personalized Generative AI win-back campaign copy (WhatsApp, Push, Email) for every high-risk segment.",
    ]:
        story.append(Paragraph(f"• {b}", S["bul"]))

    story.append(Marker("s1_4"))
    story.append(Paragraph("1.4 Scope of the Project", S["h2"]))
    story.append(Paragraph(
        f"The solution covers <b>{kpi['total_customers']:,} customers</b>, <b>28 SKUs across 7 quick-commerce categories</b>, "
        f"and <b>{kpi['total_orders']:,} order records</b> spanning <b>June 2025 – November 2026</b> across 12 Indian cities "
        "in Tier 1 (Mumbai, Bengaluru, Delhi NCR, Hyderabad), Tier 2 (Pune, Ahmedabad, Jaipur, Kochi), and Tier 3 "
        "(Indore, Lucknow, Surat, Nagpur). Real-time ERP ingestion and automated SMS dispatch are outside this academic scope "
        "and are outlined under Future Scope.",
        S["body"],
    ))
    story.append(PageBreak())

    # ---- CHAPTER 2: LITERATURE SURVEY ----
    story.append(Marker("ch2"))
    story.append(Paragraph("Chapter 2: Literature Survey", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))

    story.append(Marker("s2_1"))
    story.append(Paragraph("2.1 Introduction", S["h2"]))
    story.append(Paragraph(
        "Customer churn prediction and cohort retention modeling have evolved from simple spreadsheet attrition summaries "
        "to integrated enterprise analytics ecosystems combining relational warehouses, ensemble machine learning, cloud FP&amp;A "
        "planning tools, and large language models for automated marketing execution.",
        S["body"],
    ))

    story.append(Marker("s2_2"))
    story.append(Paragraph("2.2 Review of Existing Systems", S["h2"]))
    for b in [
        "<b>Static Spreadsheet Trackers:</b> Widely used by SMB teams, but fail to scale across tens of thousands of order lines, lack relational integrity, and cannot score churn probability or prevent formula errors.",
        "<b>Descriptive-Only BI Dashboards:</b> Traditional BI reports highlight historical cancellations or monthly revenue but rarely explain root-cause interactions (e.g., COD × Tier 3 × SLA delays) or allow interactive budget planning.",
        "<b>Standalone ML Notebooks:</b> Academic churn notebooks frequently suffer from target leakage (including recency inside churn classifiers) and stop at an AUC score without connecting predictions to retention budgets or marketing copy.",
    ]:
        story.append(Paragraph(f"• {b}", S["bul"]))

    story.append(Marker("s2_3"))
    story.append(Paragraph("2.3 Proposed System", S["h2"]))
    story.append(Paragraph(
        "Our proposed system closes the gap between <i>insight</i> and <i>action</i> by uniting four layers in one reproducible pipeline: "
        "(1) SQL Star Schema + Cohort/RFM views, (2) leakage-free Logistic Regression &amp; Random Forest churn scoring, "
        "(3) SAP Analytics Cloud / Excel / Streamlit dashboards with interactive <b>What-If Retention Budget Planning</b>, and "
        "(4) a <b>Generative AI Win-Back Playbook</b> translating risk clusters into ready-to-launch Indian quick-commerce messaging.",
        S["body"],
    ))
    story.append(PageBreak())

    # ---- CHAPTER 3: TOOLS AND TECHNOLOGIES USED ----
    story.append(Marker("ch3"))
    story.append(Paragraph("Chapter 3: Tools and Technologies Used", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))

    story.append(Marker("s3_1"))
    story.append(Paragraph("3.1 Software Used", S["h2"]))
    story.append(Marker("tab_3_1"))
    story.append(Paragraph("<b>Table 3.1: Software &amp; Platforms Used</b>", S["cap"]))
    story.append(styled_table([
        ["Software / Platform", "Version / Tier", "Role in Project"],
        ["SQLite 3", "Built-in (Python 3.11)", "Relational star-schema warehouse & analytical SQL views"],
        ["SAP Analytics Cloud (SAC)", "Cloud Planning Edition", "Data modeling, Stories, Manual Planning & Data Actions"],
        ["Microsoft Excel", "Office 365 / .xlsx", "Executive KPI workbook, heatmaps & Budget ROI Simulator"],
        ["Jupyter Notebook", "nbformat 5.11", "Interactive EDA & reproducible analysis notebook"],
        ["VS Code / Antigravity IDE", "Latest (Windows 11)", "Development, scripting, testing & documentation"],
        ["Streamlit Web Runtime", "1.68.0", "Live interactive dashboard & GenAI copilot twin"],
    ], [4.8 * cm, 3.6 * cm, 8.6 * cm]))

    story.append(Marker("s3_2"))
    story.append(Paragraph("3.2 Hardware Used", S["h2"]))
    story.append(Marker("tab_3_2"))
    story.append(Paragraph("<b>Table 3.2: Hardware Specifications</b>", S["cap"]))
    story.append(styled_table([
        ["Component", "Specification"],
        ["Operating System", "Microsoft Windows 11 (64-bit)"],
        ["Processor", "Modern Multi-Core x86_64 CPU (Intel Core i5 / Ryzen 5 or equivalent)"],
        ["RAM", "8 GB – 16 GB (minimum 4 GB for ML training & dashboard runtime)"],
        ["Storage", "500 MB free SSD space for dataset, SQLite DB, venv & artifacts"],
    ], [5.5 * cm, 11.5 * cm]))

    story.append(Marker("s3_3"))
    story.append(Paragraph("3.3 Programming Languages / Frameworks", S["h2"]))
    story.append(Marker("tab_3_3"))
    story.append(Paragraph("<b>Table 3.3: Programming Languages, Libraries &amp; Frameworks</b>", S["cap"]))
    story.append(styled_table([
        ["Language / Library", "Purpose"],
        ["Python 3.11", "Core ETL, ML modeling, visualization, Excel/PPTX/PDF automation"],
        ["SQL (ANSI / SQLite)", "Star schema DDL, CTE cohort retention, NTILE RFM segmentation"],
        ["Pandas & NumPy", "Data wrangling, feature engineering, aggregations & matrix ops"],
        ["Scikit-Learn", "Logistic Regression, Random Forest, ROC-AUC & feature importances"],
        ["Matplotlib, Seaborn & Plotly", "Static report charts, heatmaps & interactive dashboard visuals"],
        ["OpenPyXL, Python-PPTX & ReportLab", "Automated generation of Excel workbook, PPTX deck & PDF report"],
    ], [6.2 * cm, 10.8 * cm]))
    story.append(PageBreak())

    # ---- CHAPTER 4: SYSTEM ANALYSIS AND DESIGN ----
    story.append(Marker("ch4"))
    story.append(Paragraph("Chapter 4: System Analysis and Design", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))

    story.append(Marker("s4_1"))
    story.append(Paragraph("4.1 Problem Definition", S["h2"]))
    story.append(Paragraph(
        "Given historical quick-commerce order transactions across multiple Indian cities, the system must accurately "
        "flag customers at risk of churning (defined as <b>≥ 60 days inactive</b> as of snapshot date <b>2026-12-01</b>) "
        "without relying on target-leaking recency features, quantify how discount acquisition, COD payments, and delivery "
        "delays drive cancellations, and allow business planners to simulate targeted retention budgets.",
        S["body"],
    ))

    story.append(Marker("s4_2"))
    story.append(Paragraph("4.2 Functional and Non-Functional Requirements", S["h2"]))
    story.append(Marker("tab_4_1"))
    story.append(Paragraph("<b>Table 4.1: Functional &amp; Non-Functional Requirements</b>", S["cap"]))
    story.append(styled_table([
        ["Type", "Requirement Description"],
        ["Functional (FR-1)", "Store customer, product, order, and campaign data in a normalized star-schema DB."],
        ["Functional (FR-2)", "Compute monthly cohort retention (M0–M6) and RFM segments dynamically via SQL."],
        ["Functional (FR-3)", "Predict churn probability per customer and assign one of 5 actionable win-back segments."],
        ["Functional (FR-4)", "Support interactive filtering by City Tier, Payment Method, and Risk Band."],
        ["Functional (FR-5)", "Simulate campaign budgets, save rates, retained users, and ROI in Excel/SAC/Streamlit."],
        ["Non-Functional (NFR-1)", "Reproducibility: deterministic seeded pipeline (scripts 01–09) rebuilds all outputs."],
        ["Non-Functional (NFR-2)", "Performance: dashboard queries & PDF/PPTX build complete in under 60 seconds locally."],
        ["Non-Functional (NFR-3)", "Usability: clean SAP-aligned visual hierarchy; upload files well under 30 MB limit."],
    ], [4.5 * cm, 12.5 * cm]))

    story.append(Marker("s4_3"))
    story.append(Paragraph("4.3 Feasibility Study", S["h2"]))
    for b in [
        "<b>Technical Feasibility:</b> Open-source Python/SQLite stack paired with standard CSV imports for SAC and Excel ensures zero licensing blockers.",
        "<b>Economic Feasibility:</b> Built entirely with free student/open-source tooling while modeling a <b>3.66× expected campaign ROI</b> (INR 9.59L revenue saved on INR 2.62L spend).",
        "<b>Operational Feasibility:</b> Modular outputs (PDF, PPTX, Excel simulator, WhatsApp/Push copy) integrate directly into weekly Growth &amp; Operations reviews.",
    ]:
        story.append(Paragraph(f"• {b}", S["bul"]))

    story.append(Marker("s4_4"))
    story.append(Paragraph("4.4 System Architecture", S["h2"]))
    add_figure(story, DIAG_DIR / "system_architecture.png",
               "Figure 4.1: End-to-End System Architecture connecting SQL Warehouse, Python ML, BI/Planning & GenAI.",
               "fig_4_1", 16.5, S)
    story.append(PageBreak())

    story.append(Marker("s4_5"))
    story.append(Paragraph("4.5 UML Diagrams", S["h2"]))
    add_figure(story, DIAG_DIR / "uml_use_case.png",
               "Figure 4.2: UML Use Case Diagram illustrating actor interactions across Analyst, ML, Ops & Marketing roles.",
               "fig_4_2", 16.0, S)

    story.append(Marker("s4_6"))
    story.append(Paragraph("4.6 Database Design", S["h2"]))
    story.append(Marker("tab_4_2"))
    story.append(Paragraph("<b>Table 4.2: Star Schema Database Design (qcomm_churn.db)</b>", S["cap"]))
    story.append(styled_table([
        ["Table / View", "Type", "Rows", "Key Columns & Grain"],
        ["dim_customer", "Dimension", "4,000", "customer_id (PK), cohort_month, city_tier, acq_channel, pref_payment, is_plus"],
        ["dim_product", "Dimension", "28", "product_id (PK), category, avg_price_inr, margin_pct, repeat_affinity"],
        ["fact_orders", "Fact", f"{kpi['total_orders']:,}", "order_id (PK), customer_id (FK), product_id (FK), payment, SLA, status, rating"],
        ["fact_campaigns", "Planning Fact", "45", "plan_year, version, city_tier, target_segment, budget_inr, expected_rev_saved"],
        ["vw_orders_enriched", "SQL View", f"{kpi['total_orders']:,}", "Joined order + customer + product + cohort_index_month"],
        ["vw_customer_360", "SQL View", "4,000", "Aggregated per-customer metrics + 60-day churn label (is_churned)"],
    ], [3.5 * cm, 2.3 * cm, 1.8 * cm, 9.4 * cm]))

    story.append(Marker("s4_7"))
    story.append(Paragraph("4.7 Flowcharts / Algorithms", S["h2"]))
    add_figure(story, DIAG_DIR / "pipeline_flowchart.png",
               "Figure 4.3: End-to-End Data Processing Flowchart and Continuous Retention Feedback Loop.",
               "fig_4_3", 16.5, S)
    story.append(Preformatted(
        "ALGORITHM: Leakage-Free Customer Churn Scoring & Segment Routing\n"
        "1. Aggregate fact_orders per customer -> delay_rate, cancel_rate, return_rate,\n"
        "   cod_ratio, first_order_disc_pct, avg_rating, complaints, aov_inr.\n"
        "2. EXCLUDE recency_days & raw total_orders to prevent target leakage.\n"
        "3. Split dataset 75% Train / 25% Test (stratified by is_churned).\n"
        "4. Fit ColumnTransformer (StandardScaler + OneHotEncoder) + LogisticRegression / RandomForest.\n"
        "5. Select best model by ROC-AUC -> predict P(churn) for all 4,000 customers.\n"
        "6. Route Medium/High-Risk customers into 5 Win-Back Segments -> attach GenAI offer & copy.",
        S["code"],
    ))
    story.append(PageBreak())

    # ---- CHAPTER 5: IMPLEMENTATION ----
    story.append(Marker("ch5"))
    story.append(Paragraph("Chapter 5: Implementation", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))

    story.append(Marker("s5_1"))
    story.append(Paragraph("5.1 Modules Description", S["h2"]))
    for b in [
        "<b>Module 1 — Synthetic Data Generator (`01_generate_data.py`):</b> Creates realistic Indian quick-commerce customers, orders, dark-store SLAs, COD/UPI mix, and campaign planning versions.",
        "<b>Module 2 — SQLite Star Schema &amp; SQL Analytics (`02_build_sql_db.py`):</b> Executes DDL, loads CSVs, creates indexes &amp; views, and runs 8 business queries (cohorts, RFM, payment, SLA, Plus membership).",
        "<b>Module 3 — Churn ML &amp; Visualization Engine (`03_churn_model_and_eda.py`):</b> Engineers features, trains/compares LogReg vs. Random Forest, generates 8 high-resolution charts, exports SAC planning CSV, and drafts GenAI win-back copy.",
        "<b>Module 4 — Excel Executive Workbook (`04_build_excel_workbook.py`):</b> Builds 5 formula-driven sheets including Conditional-Formatted Cohort Heatmap and interactive yellow-cell Campaign ROI Simulator.",
        "<b>Module 5 — Interactive Streamlit App (`app/dashboard.py`):</b> Live clickable twin of the SAP Analytics Cloud Story &amp; Planning application with real-time filters and sliders.",
        "<b>Module 6 — Automated Reporting (`05_build_presentation.py`, `09_build_academic_pdf_report.py`):</b> Produces the upload-ready 14-slide PPTX deck and this full academic PDF report.",
    ]:
        story.append(Paragraph(f"• {b}", S["bul"]))

    story.append(Marker("s5_2"))
    story.append(Paragraph("5.2 Source Code Snippets", S["h2"]))
    story.append(Paragraph("<b>Snippet A: SQL Monthly Cohort Retention Query (`sql/cohort_and_rfm.sql`)</b>", S["body"]))
    story.append(Preformatted(
        "WITH cohort_size AS (\n"
        "  SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_users\n"
        "  FROM vw_orders_enriched WHERE cohort_index_month = 0 GROUP BY cohort_month\n"
        "), active_by_month AS (\n"
        "  SELECT cohort_month, cohort_index_month, COUNT(DISTINCT customer_id) AS active_users\n"
        "  FROM vw_orders_enriched WHERE cohort_index_month BETWEEN 0 AND 6\n"
        "  GROUP BY cohort_month, cohort_index_month\n"
        ")\n"
        "SELECT a.cohort_month, s.cohort_users,\n"
        "  ROUND(MAX(CASE WHEN cohort_index_month=1 THEN active_users*100.0/cohort_users END),1) AS M1,\n"
        "  ROUND(MAX(CASE WHEN cohort_index_month=3 THEN active_users*100.0/cohort_users END),1) AS M3\n"
        "FROM active_by_month a JOIN cohort_size s USING (cohort_month)\n"
        "GROUP BY a.cohort_month, s.cohort_users ORDER BY a.cohort_month;",
        S["code"],
    ))
    story.append(Paragraph("<b>Snippet B: Python Random Forest Churn Pipeline (`03_churn_model_and_eda.py`)</b>", S["body"]))
    story.append(Preformatted(
        "pre = ColumnTransformer([\n"
        "    ('num', StandardScaler(), num_cols),\n"
        "    ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols),\n"
        "])\n"
        "rf_pipe = Pipeline([\n"
        "    ('pre', pre),\n"
        "    ('clf', RandomForestClassifier(n_estimators=220, max_depth=8, random_state=42)),\n"
        "])\n"
        "rf_pipe.fit(X_train, y_train)\n"
        "prob = rf_pipe.predict_proba(X_test)[:, 1]",
        S["code"],
    ))
    story.append(Paragraph("<b>Snippet C: SAP Analytics Cloud Data Action Formula (`docs/SAC_BUILD_GUIDE.md`)</b>", S["body"]))
    story.append(Preformatted(
        "MEMBERSET [d/Version] = \"public.Forecast\"\n"
        "DATA([d/Measures] = \"campaign_budget_inr\") =\n"
        "    RESULTLOOKUP([d/Version] = \"public.Budget\") * (1 + %P_BUDGET_LIFT%)\n"
        "DATA([d/Measures] = \"expected_revenue_saved_inr\") =\n"
        "    RESULTLOOKUP([d/Version] = \"public.Budget\") * (1 + %P_BUDGET_LIFT% * 0.85)",
        S["code"],
    ))
    story.append(PageBreak())

    story.append(Marker("s5_3"))
    story.append(Paragraph("5.3 Screenshots (Analytical Dashboard Outputs)", S["h2"]))
    add_figure(story, CHART_DIR / "01_cohort_retention_heatmap.png",
               "Figure 5.1: Monthly Cohort Retention Heatmap (M0–M6, %).", "fig_5_1", 15.8, S)
    add_figure(story, CHART_DIR / "02_churn_by_acquisition.png",
               "Figure 5.2: Churn Rate by Acquisition Channel.", "fig_5_2", 15.0, S)
    story.append(PageBreak())

    add_figure(story, CHART_DIR / "03_payment_city_cancellation.png",
               "Figure 5.3: Cancellation Rate (%) — Payment Method × City Tier.", "fig_5_3", 15.6, S)
    add_figure(story, CHART_DIR / "04_delivery_sla_impact.png",
               "Figure 5.4: Impact of Delivery Delay on Cancellation Rate and Customer Rating.", "fig_5_4", 15.6, S)
    story.append(PageBreak())

    add_figure(story, CHART_DIR / "05_category_cancellations.png",
               "Figure 5.5: Cancellation & Return Rates by Product Category.", "fig_5_5", 15.6, S)
    add_figure(story, CHART_DIR / "06_churn_model_roc_features.png",
               "Figure 5.6: Churn Model ROC Curve Comparison & Top 10 Risk Drivers.", "fig_5_6", 16.4, S)
    story.append(PageBreak())

    add_figure(story, CHART_DIR / "07_winback_segments_risk.png",
               "Figure 5.7: Medium/High-Risk Customer Counts & Revenue at Risk (INR Lakhs).", "fig_5_7", 16.2, S)
    add_figure(story, CHART_DIR / "08_campaign_budget_roi.png",
               "Figure 5.8: Planned 2027 Retention Campaign Budget vs. Expected Revenue Saved (SAC Plan).", "fig_5_8", 15.8, S)
    story.append(PageBreak())

    # ---- CHAPTER 6: RESULTS AND DISCUSSION ----
    story.append(Marker("ch6"))
    story.append(Paragraph("Chapter 6: Results and Discussion", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))

    story.append(Marker("s6_1"))
    story.append(Paragraph("6.1 Testing Methodology", S["h2"]))
    for b in [
        "<b>Data Integrity Testing:</b> Verified foreign-key consistency across 4,000 customers and 28,649 orders with zero orphan records or NULL primary keys.",
        "<b>SQL Verification:</b> Cross-checked cohort retention percentages and payment cancellation rates between SQLite outputs and independent Pandas groupbys.",
        "<b>ML Validation:</b> Used a stratified 75/25 train-test split, explicitly excluding recency/order-count features to verify zero target leakage.",
        "<b>Artifact &amp; Formula Testing:</b> Validated Excel workbook sheet links, PPTX slide count/size, PDF structure, and Streamlit Python syntax (`py_compile`).",
    ]:
        story.append(Paragraph(f"• {b}", S["bul"]))

    story.append(Marker("s6_2"))
    story.append(Paragraph("6.2 Observations", S["h2"]))
    for b in [
        f"<b>Post-Discount Retention Cliff:</b> Average M1 retention drops to <b>{kpi['m1_avg_retention_pct']:.1f}%</b> and reaches <b>{kpi['m3_avg_retention_pct']:.1f}%</b> by M3; First-Order Discount Ad users churn at <b>{kpi['discount_acq_churn_pct']:.1f}%</b> vs. <b>{kpi['organic_acq_churn_pct']:.1f}%</b> for Organic Search.",
        f"<b>COD vs. UPI Gap:</b> Cash-on-Delivery orders cancel at <b>{kpi['cod_cancel_pct']:.1f}%</b> compared to <b>{kpi['upi_cancel_pct']:.1f}%</b> for UPI — nearly <b>2× higher</b> across every city tier.",
        f"<b>Delivery SLA Sensitivity:</b> Orders delayed &gt;5 min cancel at <b>{kpi['delayed_cancel_pct']:.1f}%</b> (vs. <b>{kpi['ontime_cancel_pct']:.1f}%</b> on-time), with severe delays reducing ratings from <b>4.10★</b> to <b>2.38★</b>.",
        f"<b>Plus Membership Stickiness:</b> Plus members churn at only <b>{kpi['plus_churn_pct']:.1f}%</b> vs. <b>{kpi['non_plus_churn_pct']:.1f}%</b> for non-members.",
    ]:
        story.append(Paragraph(f"• {b}", S["bul"]))

    story.append(Marker("s6_3"))
    story.append(Paragraph("6.3 Results Summary", S["h2"]))
    story.append(Marker("tab_6_1"))
    story.append(Paragraph("<b>Table 6.1: Monthly Cohort Retention Extract (First 8 Cohorts, %)</b>", S["cap"]))
    c_data = [["Cohort", "Users", "M0", "M1", "M2", "M3", "M4", "M5", "M6"]]
    for _, r in cohort.head(8).iterrows():
        c_data.append([str(r["cohort_month"]), f"{int(r['cohort_users']):,}"] +
                      ["—" if pd.isna(r[m]) else f"{r[m]:.1f}%" for m in ["M0", "M1", "M2", "M3", "M4", "M5", "M6"]])
    story.append(styled_table(c_data, [2.4 * cm, 1.8 * cm] + [1.82 * cm] * 7))

    story.append(Spacer(1, 0.25 * cm))
    story.append(Marker("tab_6_2"))
    story.append(Paragraph("<b>Table 6.2: RFM Customer Segmentation Summary</b>", S["cap"]))
    rfm_d = [["RFM Segment", "Customers", "Avg Recency (d)", "Avg Orders", "Total Spend (INR)", "Avg LTV (INR)"]]
    for _, r in rfm.iterrows():
        rfm_d.append([str(r["rfm_segment"]), f"{int(r['customers']):,}", f"{r['avg_recency_days']:.1f}",
                      f"{r['avg_orders']:.1f}", f"INR {r['total_spend_inr']:,.0f}", f"INR {r['avg_ltv_inr']:,.0f}"])
    story.append(styled_table(rfm_d, [4.6 * cm, 2.0 * cm, 2.5 * cm, 2.0 * cm, 3.1 * cm, 2.8 * cm]))

    story.append(Spacer(1, 0.25 * cm))
    story.append(Marker("tab_6_3"))
    story.append(Paragraph("<b>Table 6.3: Payment Method Cancellation &amp; GMV (UPI vs. COD)</b>", S["cap"]))
    p_d = [["Payment Method", "Orders", "Cancel %", "Avg Rating", "Net GMV (INR L)"]]
    for _, r in pay_df.iterrows():
        p_d.append([str(r["payment_method"]), f"{int(r['orders']):,}", f"{r['cancel_pct']:.1f}%",
                    f"{r['avg_rating']:.2f}", f"{r['gmv_lakhs']:.2f}"])
    story.append(styled_table(p_d, [4.4 * cm, 3.0 * cm, 3.2 * cm, 2.8 * cm, 3.6 * cm]))

    story.append(Spacer(1, 0.25 * cm))
    story.append(Marker("tab_6_4"))
    story.append(Paragraph("<b>Table 6.4: City Tier Retention, Delay &amp; COD Share</b>", S["cap"]))
    t_d = [["City Tier", "Customers", "Churn %", "Avg Delay %", "COD Share %"]]
    for _, r in tier_df.iterrows():
        t_d.append([str(r["city_tier"]), f"{int(r['customers']):,}", f"{r['churn_pct']:.1f}%",
                    f"{r['delay_pct']:.1f}%", f"{r['cod_pct']:.1f}%"])
    story.append(styled_table(t_d, [3.4 * cm, 3.4 * cm, 3.4 * cm, 3.4 * cm, 3.4 * cm]))

    story.append(Spacer(1, 0.25 * cm))
    story.append(Marker("tab_6_5"))
    story.append(Paragraph("<b>Table 6.5: Churn Prediction ML Model Evaluation Metrics</b>", S["cap"]))
    m_d = [["Model", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]]
    for m_name, mm in kpi["model_metrics"].items():
        tag = f"{m_name} ★" if m_name == kpi["best_model"] else m_name
        m_d.append([tag, f"{mm['accuracy']:.3f}", f"{mm['precision']:.3f}",
                    f"{mm['recall']:.3f}", f"{mm['f1']:.3f}", f"{mm['roc_auc']:.3f}"])
    story.append(styled_table(m_d, [4.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm]))

    story.append(Spacer(1, 0.25 * cm))
    story.append(Marker("tab_6_6"))
    story.append(Paragraph("<b>Table 6.6: 2027 Retention Campaign Budget &amp; ROI Summary (SAC Plan)</b>", S["cap"]))
    camp_d = [["Target Segment", "Users", "Budget (INR)", "Rev Saved (INR)", "ROI Multiple"]]
    for _, r in cat_df.iterrows():
        camp_d.append([str(r["target_segment"]), f"{int(r['users']):,}", f"INR {r['budget']:,.0f}",
                       f"INR {r['saved']:,.0f}", f"{r['saved']/r['budget']:.2f}×"])
    camp_d.append(["TOTAL PLAN", f"{int(cat_df['users'].sum()):,}",
                   f"INR {cat_df['budget'].sum():,.0f}", f"INR {cat_df['saved'].sum():,.0f}",
                   f"{cat_df['saved'].sum()/cat_df['budget'].sum():.2f}×"])
    story.append(styled_table(camp_d, [5.0 * cm, 2.2 * cm, 3.4 * cm, 3.6 * cm, 2.8 * cm], hdr_bg=TEAL))

    story.append(Marker("s6_4"))
    story.append(Paragraph("6.4 Discussion (Business Impact &amp; GenAI Win-Back Strategy)", S["h2"]))
    story.append(Paragraph(
        "The empirical results demonstrate that retention spend yields far higher return when paired with root-cause "
        "diagnosis rather than uniform coupons. <i>Delayed-Delivery Detractors</i> generate the highest simulated ROI "
        "(<b>4.5×</b>) because a fast apology credit recovers otherwise satisfied shoppers harmed by a dark-store bottleneck. "
        "Below are the personalized Generative AI win-back messages designed for deployment:",
        S["body"],
    ))
    for seg_t, copy in [
        ("Delayed-Delivery Detractors (INR 100 Credit + 3 Free Priority Drops)",
         "\"We owe you a faster run! Your last delivery missed our 15-min promise. Grab INR 100 instant credit + 3 FREE Priority deliveries today.\""),
        ("COD Cancel-Prone (INR 60 Off First Prepaid UPI Order)",
         "\"Skip the cash hassle! Pay with UPI on orders INR 299+ and unlock INR 60 OFF + zero handling fee.\""),
        ("At-Risk High-Value (Free 3-Month Plus Pass + INR 150 Voucher)",
         "\"We miss our VIP shopper! Here's a FREE 3-month Plus Pass + INR 150 off your next restock.\""),
        ("Discount Hunters (3-Order Streak — INR 200 Total Rewards)",
         "\"Complete a 3-order fortnightly streak on milk, veggies & snacks to unlock INR 200 in rewards. Start with INR 40 OFF today.\""),
        ("Hibernating Regulars (INR 50 Pantry Welcome-Back Coupon)",
         "\"Fresh stock is 12 mins away! Enjoy INR 50 OFF your welcome-back basket (min INR 249).\""),
    ]:
        story.append(Paragraph(f"<b>{seg_t}:</b> {copy}", S["quote"]))
    story.append(PageBreak())

    # ---- CHAPTER 7: CONCLUSION ----
    story.append(Marker("ch7"))
    story.append(Paragraph("Chapter 7: Conclusion", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))
    story.append(Paragraph(
        "This capstone project successfully designed, implemented, and validated an end-to-end <b>Indian E-Commerce &amp; "
        "Quick-Commerce Customer Churn &amp; Retention Dashboard</b> addressing the core profitability challenge faced by "
        "rapid-delivery platforms. By integrating SQL cohort/RFM modeling, leakage-free Machine Learning churn scoring "
        f"(<b>Random Forest ROC-AUC = {kpi['model_metrics'][kpi['best_model']]['roc_auc']:.3f}</b>), Excel and SAP Analytics Cloud "
        f"planning models (<b>{kpi['campaign_roi_x']:.2f}× projected campaign ROI</b>), and Generative AI win-back messaging, "
        "the solution demonstrates how data analytics translates directly into actionable, revenue-saving business decisions.",
        S["body"],
    ))
    story.append(Paragraph(
        "The project fulfills every technical pillar of our completed IBM Data Analyst and SAP Analytics Cloud courses, "
        "producing ready-to-deploy deliverables including a SQLite warehouse, interactive Streamlit web app, formula-driven "
        "Excel workbook, SAC build guide, 14-slide executive PPTX deck, and this structured academic report.",
        S["body"],
    ))
    story.append(PageBreak())

    # ---- CHAPTER 8: FUTURE SCOPE ----
    story.append(Marker("ch8"))
    story.append(Paragraph("Chapter 8: Future Scope", S["ch"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=SAP_BLUE, spaceAfter=8))
    for b in [
        "<b>Real-Time Streaming &amp; ERP Integration:</b> Connect live SAP S/4HANA / OData order feeds and dark-store telemetry via Apache Kafka or SAP Datasphere for instant SLA-breach recovery triggers.",
        "<b>Survival Analysis &amp; Uplift Modeling:</b> Extend binary churn scoring to Cox Proportional Hazards and Uplift Models to identify <i>persuadable</i> customers rather than those who would return organically.",
        "<b>Live LLM API Integration:</b> Connect enterprise Generative AI APIs (e.g., Gemini / SAP Generative AI Hub) for multilingual regional copy (Hindi, Marathi, Tamil, Telugu, Gujarati) inside SAC Stories.",
        "<b>Closed-Loop A/B Experimentation:</b> Automatically ingest WhatsApp/Push open, click, and redemption metrics back into the SQLite/SAC warehouse to continuously calibrate incentive ROI.",
        "<b>Dark-Store Inventory &amp; Demand Forecasting:</b> Link stockout alerts directly to customer churn scores to prevent cancellations before orders are placed.",
    ]:
        story.append(Paragraph(f"• {b}", S["bul"]))

    return story


def main():
    print("Building Full Academic PDF Report with Exact Two-Pass TOC...")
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
    cat_df = pd.read_sql_query("""
        SELECT target_segment, SUM(targeted_customers) AS users,
               SUM(campaign_budget_inr) AS budget,
               SUM(expected_revenue_saved_inr) AS saved
        FROM fact_campaigns WHERE version = 'Budget'
        GROUP BY target_segment ORDER BY saved DESC
    """, conn)
    conn.close()

    S = build_styles()

    # Pass 1: collect exact page numbers
    collector = {}
    doc1 = ReportDoc(str(OUT_PATH), collector=collector, pagesize=A4,
                     title="Indian Quick-Commerce Customer Churn & Retention Dashboard — Capstone Report")
    doc1.build(build_story({}, kpi, cohort, rfm, pay_df, tier_df, cat_df, S))

    # Pass 2: render final PDF with exact page numbers in TOC / List of Tables / List of Figures
    doc2 = ReportDoc(str(OUT_PATH), collector={}, pagesize=A4,
                     title="Indian Quick-Commerce Customer Churn & Retention Dashboard — Capstone Report")
    doc2.build(build_story(collector, kpi, cohort, rfm, pay_df, tier_df, cat_df, S))

    size_kb = OUT_PATH.stat().st_size / 1024
    print(f"  Saved Academic PDF ({size_kb:.1f} KB, exact TOC mapped across {len(collector)} bookmarks) -> {OUT_PATH}")
    print("  Sample TOC pages:", {k: collector[k] for k in ["fm_cert", "fm_toc", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "ch7", "ch8", "ref"] if k in collector})


if __name__ == "__main__":
    main()
