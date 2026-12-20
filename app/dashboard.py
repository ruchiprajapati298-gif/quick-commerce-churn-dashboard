"""
app/dashboard.py
----------------
Interactive Indian Quick-Commerce Customer Churn & Retention Dashboard (Streamlit).
Acts as a live clickable twin of the SAP Analytics Cloud (SAC) Story & Planning app.

Run:
    C:\sap_qcomm_venv\Scripts\streamlit.exe run app/dashboard.py
"""

from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "qcomm_churn.db"
PROC_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "outputs"

st.set_page_config(
    page_title="Quick-Commerce Churn & Retention",
    page_icon="🛒",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.2rem; }
    [data-testid="stMetric"] {
        background: #F4F7FB;
        border: 1px solid #D8E2EE;
        border-top: 3px solid #0070F2;
        padding: 12px 16px;
        border-radius: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_all():
    conn = sqlite3.connect(DB_PATH)
    orders = pd.read_sql_query("SELECT * FROM vw_orders_enriched", conn)
    conn.close()
    scored = pd.read_csv(PROC_DIR / "scored_customers.csv")
    cohort = pd.read_csv(PROC_DIR / "cohort_retention.csv")
    return orders, scored, cohort


orders, scored, cohort = load_all()

st.sidebar.title("🎛️ Story Filters")
st.sidebar.caption("Mirrors SAP Analytics Cloud Input Controls")

tiers = sorted(scored["city_tier"].unique().tolist())
sel_tiers = st.sidebar.multiselect("City Tier", tiers, default=tiers)
pays = sorted(scored["preferred_payment"].unique().tolist())
sel_pays = st.sidebar.multiselect("Preferred Payment", pays, default=pays)
risks = ["Low Risk", "Medium Risk", "High Risk"]
sel_risks = st.sidebar.multiselect("Churn Risk Band", risks, default=risks)

f_cust = scored[
    scored["city_tier"].isin(sel_tiers)
    & scored["preferred_payment"].isin(sel_pays)
    & scored["risk_band"].isin(sel_risks)
]
f_ord = orders[orders["customer_id"].isin(f_cust["customer_id"])]

st.title("🛒 Indian Quick-Commerce Churn & Retention Dashboard")
st.caption("Blinkit / Swiggy Instamart / Zepto / Myntra Model  •  SQL Cohorts & RFM  •  Python Churn ML  •  SAC Budget Planner  •  GenAI Win-Back")

tabs = st.tabs([
    "📊 Overview & Cohorts",
    "💳 City Tier, UPI/COD & SLA",
    "🤖 Churn Risk & Watchlist",
    "🧮 Campaign Budget Simulator",
    "✨ GenAI Win-Back Copy",
])

with tabs[0]:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Customers (Filtered)", f"{len(f_cust):,}")
    c2.metric("Churn Rate %", f"{f_cust['is_churned'].mean()*100:.1f}%" if len(f_cust) else "0%")
    c3.metric("Orders", f"{len(f_ord):,}")
    c4.metric("Cancel Rate %", f"{(f_ord['order_status']=='Cancelled').mean()*100:.1f}%" if len(f_ord) else "0%")
    c5.metric("Net GMV (₹)", f"₹{f_ord['net_order_value_inr'].sum()/1e5:,.1f} L")

    col1, col2 = st.columns([1.2, 1])
    with col1:
        ch_data = cohort.set_index("cohort_month")[["M0", "M1", "M2", "M3", "M4", "M5", "M6"]].head(12)
        fig_h = px.imshow(
            ch_data, text_auto=".0f", color_continuous_scale="YlGnBu",
            title="Monthly Cohort Retention Heatmap (M0–M6, %)",
            aspect="auto",
        )
        fig_h.update_layout(height=390, xaxis_title="Months Since Signup", yaxis_title="Cohort")
        st.plotly_chart(fig_h, use_container_width=True)
    with col2:
        acq = f_cust.groupby("acquisition_channel", as_index=False)["is_churned"].mean()
        acq["churn_pct"] = acq["is_churned"] * 100
        fig_a = px.bar(
            acq.sort_values("churn_pct"), x="churn_pct", y="acquisition_channel",
            orientation="h", title="Churn Rate % by Acquisition Channel",
            color="churn_pct", color_continuous_scale="RdYlGn_r",
        )
        fig_a.update_layout(height=390, yaxis_title="", xaxis_title="Churn Rate %")
        st.plotly_chart(fig_a, use_container_width=True)

with tabs[1]:
    col_a, col_b = st.columns(2)
    with col_a:
        pm = f_ord.groupby(["city_tier", "payment_method"], as_index=False).agg(
            cancel_pct=("order_status", lambda s: (s == "Cancelled").mean() * 100)
        )
        fig_pm = px.bar(
            pm, x="payment_method", y="cancel_pct", color="city_tier",
            barmode="group", title="Cancellation % — Payment Method × City Tier",
        )
        fig_pm.update_layout(height=380, xaxis_title="", yaxis_title="Cancel Rate %")
        st.plotly_chart(fig_pm, use_container_width=True)
    with col_b:
        od = f_ord.copy()
        od["sla_status"] = np.where(od["is_delayed"] == 1, "Delayed (>5m past SLA)", "On-Time")
        ds = od.groupby("sla_status", as_index=False).agg(
            cancel_pct=("order_status", lambda s: (s == "Cancelled").mean() * 100),
            avg_rating=("customer_rating", "mean"),
        )
        fig_s = px.bar(
            ds, x="sla_status", y="cancel_pct", text_auto=".1f",
            title="Delivery SLA Delay vs. Cancellation Rate %",
            color="sla_status", color_discrete_map={"On-Time": "#1B7F4B", "Delayed (>5m past SLA)": "#C62828"},
        )
        fig_s.update_layout(height=380, showlegend=False, xaxis_title="", yaxis_title="Cancel Rate %")
        st.plotly_chart(fig_s, use_container_width=True)

    cat = f_ord.groupby("category", as_index=False).agg(
        cancel_pct=("order_status", lambda s: (s == "Cancelled").mean() * 100),
        return_pct=("order_status", lambda s: (s == "Returned").mean() * 100),
        orders=("order_id", "count"),
    )
    fig_c = px.bar(
        cat, x="category", y=["cancel_pct", "return_pct"],
        title="Cancellation & Return Rates by Category", barmode="stack",
    )
    fig_c.update_layout(height=340, xaxis_title="", yaxis_title="% of Orders")
    st.plotly_chart(fig_c, use_container_width=True)

with tabs[2]:
    wb = f_cust[f_cust["winback_segment"] != "Healthy / Retain"]
    c1, c2 = st.columns(2)
    with c1:
        seg = wb.groupby("winback_segment", as_index=False).agg(
            customers=("customer_id", "count"), rev=("lifetime_spend_inr", "sum")
        )
        fig_seg = px.bar(seg, x="winback_segment", y="rev", color="winback_segment",
                         title="Revenue at Risk (₹) by High-Risk Segment")
        fig_seg.update_layout(height=350, showlegend=False, xaxis_title="", yaxis_title="₹")
        st.plotly_chart(fig_seg, use_container_width=True)
    with c2:
        fig_hist = px.histogram(f_cust, x="churn_probability", nbins=25, color="risk_band",
                                title="Predicted Churn Probability Distribution")
        fig_hist.update_layout(height=350, xaxis_title="Churn Probability")
        st.plotly_chart(fig_hist, use_container_width=True)

    st.subheader("High-Risk Customer Priority List")
    wl = f_cust[f_cust["risk_band"] == "High Risk"].sort_values(
        ["lifetime_spend_inr", "churn_probability"], ascending=False
    ).head(100)
    st.dataframe(
        wl[["customer_id", "city", "city_tier", "preferred_payment", "acquisition_channel",
            "delay_rate_pct", "cancel_rate", "lifetime_spend_inr", "churn_probability", "winback_segment"]],
        use_container_width=True, hide_index=True,
    )

with tabs[3]:
    st.subheader("🧮 Interactive Retention Campaign Budget & ROI Simulator")
    col1, col2, col3 = st.columns(3)
    with col1:
        inc_mult = st.slider("Incentive Spend Multiplier", 0.5, 2.0, 1.0, 0.1)
    with col2:
        save_lift = st.slider("Expected Save Rate Uplift (+/- pp)", -10.0, 15.0, 0.0, 1.0)
    with col3:
        ltv_6m = st.slider("Avg 6-Month Retained LTV (₹)", 800, 3500, 1850, 50)

    params = [
        ("Delayed-Delivery Detractors", 150, 0.38),
        ("COD Cancel-Prone", 120, 0.24),
        ("At-Risk High-Value", 180, 0.34),
        ("Discount Hunters", 95, 0.19),
        ("Hibernating Regulars", 110, 0.21),
    ]
    rows = []
    for seg_name, base_inc, base_sr in params:
        n = int((f_cust["winback_segment"] == seg_name).sum())
        inc = round(base_inc * inc_mult)
        sr = np.clip(base_sr + save_lift / 100.0, 0.05, 0.85)
        budget = n * inc
        retained = int(round(n * sr))
        saved_rev = retained * ltv_6m
        rows.append((seg_name, n, inc, budget, sr * 100, retained, saved_rev, saved_rev / budget if budget else 0))
    sim_df = pd.DataFrame(rows, columns=[
        "Segment", "Target Users", "Incentive (₹)", "Budget (₹)",
        "Save Rate %", "Retained Users", "Revenue Saved (₹)", "ROI (x)"
    ])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Budget", f"₹{sim_df['Budget (₹)'].sum()/1e5:.2f} L")
    m2.metric("Expected Retained", f"{sim_df['Retained Users'].sum():,}")
    m3.metric("Revenue Saved", f"₹{sim_df['Revenue Saved (₹)'].sum()/1e5:.2f} L")
    tot_roi = sim_df["Revenue Saved (₹)"].sum() / sim_df["Budget (₹)"].sum() if sim_df["Budget (₹)"].sum() else 0
    m4.metric("Blended ROI", f"{tot_roi:.2f}×")

    fig_sim = go.Figure()
    fig_sim.add_trace(go.Bar(x=sim_df["Segment"], y=sim_df["Budget (₹)"], name="Budget (₹)", marker_color="#9EB8D9"))
    fig_sim.add_trace(go.Bar(x=sim_df["Segment"], y=sim_df["Revenue Saved (₹)"], name="Revenue Saved (₹)", marker_color="#1B7F4B"))
    fig_sim.update_layout(barmode="group", height=360, title="Simulated Budget vs. Expected Revenue Saved (₹)")
    st.plotly_chart(fig_sim, use_container_width=True)
    st.dataframe(sim_df, use_container_width=True, hide_index=True)

with tabs[4]:
    st.subheader("✨ GenAI Personalized Win-Back Playbook")
    pb_path = OUT_DIR / "genai_winback_playbook.md"
    if pb_path.exists():
        st.markdown(pb_path.read_text(encoding="utf-8"))
