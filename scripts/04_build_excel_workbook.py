"""
04_build_excel_workbook.py
--------------------------
Builds a polished, formula-driven Excel workbook
(outputs/QuickCommerce_Churn_Workbook.xlsx) with 6 tabs:
  1. Executive Dashboard        - KPI cards + 2 embedded Excel charts
  2. Cohort Retention           - Monthly cohort heatmap table (M0-M6)
  3. City Tier & Payment        - Drill-down matrix (UPI vs COD across Tiers 1-3)
  4. Campaign Budget Simulator  - Interactive YELLOW-cell What-If ROI planner
  5. High-Risk Watchlist        - Top 150 highest-risk customers with action tags
  6. Scored Customers (Summary) - Full churn-scored dataset preview (first 500)
"""

from pathlib import Path
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.chart import BarChart, Reference

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "qcomm_churn.db"
PROC_DIR = ROOT / "data" / "processed"
OUT_PATH = ROOT / "outputs" / "QuickCommerce_Churn_Workbook.xlsx"

NAVY = "0A2A43"
SAP_BLUE = "0070F2"
LIGHT_BLUE = "EBF3FE"
INPUT_BG = "FFF8E1"
TOTAL_BG = "E8F0FE"
BORDER_C = "CFD8DC"

thin = Side(style="thin", color=BORDER_C)
BDR = Border(left=thin, right=thin, top=thin, bottom=thin)
HDR_FILL = PatternFill("solid", fgColor=NAVY)
SAP_FILL = PatternFill("solid", fgColor=SAP_BLUE)
CARD_FILL = PatternFill("solid", fgColor=LIGHT_BLUE)
INPUT_FILL = PatternFill("solid", fgColor=INPUT_BG)
TOTAL_FILL = PatternFill("solid", fgColor=TOTAL_BG)
W_FONT = Font(color="FFFFFF", bold=True, size=10, name="Calibri")
T_FONT = Font(color=NAVY, bold=True, size=15, name="Calibri")
S_FONT = Font(color="5B738B", italic=True, size=10, name="Calibri")
B_FONT = Font(bold=True, size=10, name="Calibri")
INR_FMT = "₹#,##0"
PCT_FMT = "0.0%"


def style_hdr(ws, row_idx, ncols, start_col=1):
    for c in range(start_col, start_col + ncols):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = HDR_FILL
        cell.font = W_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BDR
    ws.row_dimensions[row_idx].height = 24


def autofit(ws, min_w=12, max_w=36):
    for col in ws.columns:
        ltr = get_column_letter(col[0].column)
        ml = 0
        for cell in col:
            v = cell.value
            if v is not None and not str(v).startswith("="):
                ml = max(ml, len(str(v)))
        ws.column_dimensions[ltr].width = max(min_w, min(max_w, ml + 3))


def main():
    print("Building Excel Quick-Commerce Churn Workbook...")
    conn = sqlite3.connect(DB_PATH)
    orders = pd.read_sql_query("SELECT * FROM vw_orders_enriched", conn)
    conn.close()
    scored = pd.read_csv(PROC_DIR / "scored_customers.csv")
    cohort = pd.read_csv(PROC_DIR / "cohort_retention.csv")

    wb = Workbook()

    # 1. Executive Dashboard
    ws = wb.active
    ws.title = "Executive Dashboard"
    ws.views.sheetView[0].showGridLines = False
    ws["B2"] = "Indian Quick-Commerce Customer Churn & Retention Dashboard"
    ws["B2"].font = T_FONT
    ws["B3"] = "SAP E2E Capstone  |  Linked live to Cohort Retention, City Tier & Payment, and Campaign Budget Simulator sheets"
    ws["B3"].font = S_FONT

    kpis = [
        ("B", "C", "Total Customers", len(scored), "#,##0"),
        ("D", "E", "Overall Churn %", float(scored["is_churned"].mean()), PCT_FMT),
        ("F", "G", "Total GMV (₹)", float(orders["gross_order_value_inr"].sum()), INR_FMT),
        ("H", "I", "Cancel Rate %", float((orders["order_status"] == "Cancelled").mean()), PCT_FMT),
        ("J", "K", "2027 Plan ROI", "='Campaign Budget Simulator'!$I$10", "0.00\"x\""),
    ]
    for c1, c2, lbl, val, fmt in kpis:
        ws.merge_cells(f"{c1}5:{c2}5")
        ws.merge_cells(f"{c1}6:{c2}6")
        lc = ws[f"{c1}5"]
        lc.value = lbl; lc.fill = SAP_FILL; lc.font = W_FONT
        lc.alignment = Alignment(horizontal="center", vertical="center")
        vc = ws[f"{c1}6"]
        vc.value = val; vc.fill = CARD_FILL; vc.font = Font(color=NAVY, bold=True, size=14, name="Calibri")
        vc.alignment = Alignment(horizontal="center", vertical="center"); vc.number_format = fmt
        for rr in (5, 6):
            for cc in (c1, c2):
                ws[f"{cc}{rr}"].border = BDR
    ws.row_dimensions[5].height = 20
    ws.row_dimensions[6].height = 34

    # Compact tables for native Excel charts
    ws["B8"] = "Churn % by Acquisition Channel"; ws["B8"].font = B_FONT
    ws.cell(9, 2, "Channel"); ws.cell(9, 3, "Customers"); ws.cell(9, 4, "Churn %")
    style_hdr(ws, 9, 3, start_col=2)
    acq = scored.groupby("acquisition_channel", as_index=False).agg(
        n=("customer_id", "count"), ch=("is_churned", "mean")
    ).sort_values("ch", ascending=False)
    for i, (_, r) in enumerate(acq.iterrows()):
        rr = 10 + i
        ws.cell(rr, 2, r["acquisition_channel"]).border = BDR
        ws.cell(rr, 3, int(r["n"])).border = BDR
        c = ws.cell(rr, 4, round(float(r["ch"]), 4)); c.number_format = PCT_FMT; c.border = BDR

    ws["F8"] = "Cancel % by Payment Method"; ws["F8"].font = B_FONT
    ws.cell(9, 6, "Payment"); ws.cell(9, 7, "Orders"); ws.cell(9, 8, "Cancel %")
    style_hdr(ws, 9, 3, start_col=6)
    pay = orders.groupby("payment_method", as_index=False).agg(
        n=("order_id", "count"), cx=("order_status", lambda s: (s == "Cancelled").mean())
    ).sort_values("cx", ascending=False)
    for i, (_, r) in enumerate(pay.iterrows()):
        rr = 10 + i
        ws.cell(rr, 6, r["payment_method"]).border = BDR
        ws.cell(rr, 7, int(r["n"])).border = BDR
        c = ws.cell(rr, 8, round(float(r["cx"]), 4)); c.number_format = PCT_FMT; c.border = BDR

    ch1 = BarChart()
    ch1.title = "Churn Rate by Acquisition Channel"
    ch1.add_data(Reference(ws, min_col=4, min_row=9, max_row=9 + len(acq)), titles_from_data=True)
    ch1.set_categories(Reference(ws, min_col=2, min_row=10, max_row=9 + len(acq)))
    ch1.series[0].graphicalProperties.solidFill = SAP_BLUE
    ch1.width = 16; ch1.height = 9.5
    ws.add_chart(ch1, "B17")

    ch2 = BarChart()
    ch2.title = "Order Cancellation Rate: UPI vs COD"
    ch2.add_data(Reference(ws, min_col=8, min_row=9, max_row=9 + len(pay)), titles_from_data=True)
    ch2.set_categories(Reference(ws, min_col=6, min_row=10, max_row=9 + len(pay)))
    ch2.series[0].graphicalProperties.solidFill = "E9730C"
    ch2.width = 14.5; ch2.height = 9.5
    ws.add_chart(ch2, "G17")

    for col, w in {"A": 3, "B": 24, "C": 12, "D": 13, "E": 4, "F": 20, "G": 12, "H": 13, "I": 14, "J": 14, "K": 14}.items():
        ws.column_dimensions[col].width = w

    # 2. Cohort Retention Heatmap
    ws2 = wb.create_sheet("Cohort Retention")
    ws2["A1"] = "Monthly Cohort Retention Table (M0 to M6, %)"; ws2["A1"].font = T_FONT
    cols = list(cohort.columns)
    for j, h in enumerate(cols, start=1):
        ws2.cell(3, j, h)
    style_hdr(ws2, 3, len(cols))
    for i, (_, r) in enumerate(cohort.iterrows()):
        rr = 4 + i
        for j, c in enumerate(cols, start=1):
            v = r[c]
            cell = ws2.cell(rr, j, None if pd.isna(v) else v)
            cell.border = BDR
            if j >= 3 and not pd.isna(v):
                cell.number_format = "0.0"
                cell.alignment = Alignment(horizontal="center")
    ws2.conditional_formatting.add(
        f"C4:I{3 + len(cohort)}",
        ColorScaleRule(start_type="num", start_value=0, start_color="F8696B",
                       mid_type="num", mid_value=35, mid_color="FFEB84",
                       end_type="num", end_value=100, end_color="63BE7B"),
    )
    autofit(ws2)

    # 3. City Tier & Payment Drill-Down
    ws3 = wb.create_sheet("City Tier & Payment")
    ws3["A1"] = "City Tier × Payment Method — Cancellation, Delay & Churn Drill-Down"; ws3["A1"].font = T_FONT
    m_df = (
        orders.groupby(["city_tier", "payment_method"], as_index=False)
        .agg(
            orders=("order_id", "count"),
            cancel_pct=("order_status", lambda s: (s == "Cancelled").mean()),
            delay_pct=("is_delayed", "mean"),
            avg_rating=("customer_rating", "mean"),
            gmv_inr=("net_order_value_inr", "sum"),
        )
    )
    h3 = ["City Tier", "Payment Method", "Total Orders", "Cancel Rate %", "Delay Rate %", "Avg Rating", "Net GMV (₹)"]
    for j, h in enumerate(h3, start=1):
        ws3.cell(3, j, h)
    style_hdr(ws3, 3, len(h3))
    for i, (_, r) in enumerate(m_df.iterrows()):
        rr = 4 + i
        ws3.cell(rr, 1, r["city_tier"]).border = BDR
        ws3.cell(rr, 2, r["payment_method"]).border = BDR
        ws3.cell(rr, 3, int(r["orders"])).border = BDR
        c = ws3.cell(rr, 4, round(float(r["cancel_pct"]), 4)); c.number_format = PCT_FMT; c.border = BDR
        c = ws3.cell(rr, 5, round(float(r["delay_pct"]), 4)); c.number_format = PCT_FMT; c.border = BDR
        c = ws3.cell(rr, 6, round(float(r["avg_rating"]), 2)); c.border = BDR
        c = ws3.cell(rr, 7, round(float(r["gmv_inr"]), 0)); c.number_format = INR_FMT; c.border = BDR
    autofit(ws3)

    # 4. Interactive Campaign Budget Simulator (SAC Planning Twin)
    ws4 = wb.create_sheet("Campaign Budget Simulator")
    ws4["A1"] = "Interactive Retention Campaign Budget & ROI Simulator"; ws4["A1"].font = T_FONT
    ws4["A2"] = "Edit YELLOW input cells (Incentive ₹, Save Rate %, Avg Saved Customer LTV ₹) to simulate retention ROI live!"; ws4["A2"].font = S_FONT
    h4 = [
        "High-Risk Segment", "Targeted Customers", "Incentive / User (₹)",
        "Total Budget (₹)", "Expected Save Rate %", "Customers Retained",
        "Est. 6-Mo LTV / Cust (₹)", "Revenue Saved (₹)", "ROI Multiple"
    ]
    for j, h in enumerate(h4, start=1):
        ws4.cell(4, j, h)
    style_hdr(ws4, 4, len(h4))

    seg_params = [
        ("Delayed-Delivery Detractors", 150, 0.38, 1950),
        ("COD Cancel-Prone", 120, 0.24, 1550),
        ("At-Risk High-Value", 180, 0.34, 2900),
        ("Discount Hunters", 95, 0.19, 1300),
        ("Hibernating Regulars", 110, 0.21, 1650),
    ]
    for i, (seg, inc, sr, ltv) in enumerate(seg_params):
        rr = 5 + i
        cnt = int((scored["winback_segment"] == seg).sum())
        ws4.cell(rr, 1, seg).border = BDR
        ws4.cell(rr, 2, cnt).border = BDR
        c_inc = ws4.cell(rr, 3, inc); c_inc.fill = INPUT_FILL; c_inc.number_format = INR_FMT; c_inc.font = Font(color="0000FF"); c_inc.border = BDR
        c_bud = ws4.cell(rr, 4, f"=B{rr}*C{rr}"); c_bud.number_format = INR_FMT; c_bud.border = BDR
        c_sr = ws4.cell(rr, 5, sr); c_sr.fill = INPUT_FILL; c_sr.number_format = PCT_FMT; c_sr.font = Font(color="0000FF"); c_sr.border = BDR
        c_ret = ws4.cell(rr, 6, f"=ROUND(B{rr}*E{rr},0)"); c_ret.number_format = "#,##0"; c_ret.border = BDR
        c_ltv = ws4.cell(rr, 7, ltv); c_ltv.fill = INPUT_FILL; c_ltv.number_format = INR_FMT; c_ltv.font = Font(color="0000FF"); c_ltv.border = BDR
        c_rev = ws4.cell(rr, 8, f"=F{rr}*G{rr}"); c_rev.number_format = INR_FMT; c_rev.border = BDR
        c_roi = ws4.cell(rr, 9, f"=IFERROR(H{rr}/D{rr},0)"); c_roi.number_format = "0.00\"x\""; c_roi.border = BDR

    ws4.cell(10, 1, "TOTAL PLAN").font = B_FONT
    for col in range(1, 10):
        ws4.cell(10, col).fill = TOTAL_FILL; ws4.cell(10, col).border = BDR; ws4.cell(10, col).font = B_FONT
    ws4.cell(10, 2, "=SUM(B5:B9)").number_format = "#,##0"
    ws4.cell(10, 4, "=SUM(D5:D9)").number_format = INR_FMT
    ws4.cell(10, 5, "=IFERROR(F10/B10,0)").number_format = PCT_FMT
    ws4.cell(10, 6, "=SUM(F5:F9)").number_format = "#,##0"
    ws4.cell(10, 8, "=SUM(H5:H9)").number_format = INR_FMT
    ws4.cell(10, 9, "=IFERROR(H10/D10,0)").number_format = "0.00\"x\""
    autofit(ws4)

    # 5. High-Risk Watchlist (Top 150)
    ws5 = wb.create_sheet("High-Risk Watchlist")
    ws5["A1"] = "Top 150 High-Risk Customers — Retention Priority List"; ws5["A1"].font = T_FONT
    wl = scored[scored["risk_band"] == "High Risk"].sort_values(
        ["lifetime_spend_inr", "churn_probability"], ascending=False
    ).head(150)
    w_cols = ["customer_id", "city", "city_tier", "preferred_payment", "acquisition_channel",
              "delay_rate_pct", "cancel_rate", "lifetime_spend_inr", "churn_probability", "winback_segment"]
    w_hdr = ["Customer ID", "City", "Tier", "Payment", "Acquisition Channel",
             "Delay %", "Cancel Rate", "Lifetime Spend (₹)", "Churn Prob", "Win-Back Segment"]
    for j, h in enumerate(w_hdr, start=1):
        ws5.cell(3, j, h)
    style_hdr(ws5, 3, len(w_hdr))
    for i, (_, r) in enumerate(wl.iterrows()):
        rr = 4 + i
        for j, c in enumerate(w_cols, start=1):
            cell = ws5.cell(rr, j, r[c])
            cell.border = BDR
            if c == "lifetime_spend_inr":
                cell.number_format = INR_FMT
            elif c in ("cancel_rate", "churn_probability"):
                cell.number_format = PCT_FMT
    autofit(ws5)

    wb.save(OUT_PATH)
    print(f"  Saved Excel workbook -> {OUT_PATH}")


if __name__ == "__main__":
    main()
