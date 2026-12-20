"""
03_churn_model_and_eda.py
-------------------------
Trains Churn Prediction models (Logistic Regression vs. Random Forest) using
operational & acquisition features (no recency leakage!), evaluates ROC-AUC /
F1 / Precision / Recall, builds 8 executive charts in outputs/charts/,
exports SAC-ready planning CSV, and writes outputs/genai_winback_playbook.md.
"""

from pathlib import Path
import json
import sqlite3
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, roc_curve
)

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "qcomm_churn.db"
PROC_DIR = ROOT / "data" / "processed"
CHART_DIR = ROOT / "outputs" / "charts"
OUT_DIR = ROOT / "outputs"
CHART_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#0A2A43"
SAP_BLUE = "#0070F2"
TEAL = "#00A3A6"
AMBER = "#E9730C"
RED = "#C62828"
GREEN = "#1B7F4B"
PURPLE = "#6C5CE7"
SLATE = "#5B738B"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#D0D7DE",
    "font.family": "DejaVu Sans",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
})


def load_data():
    conn = sqlite3.connect(DB_PATH)
    orders = pd.read_sql_query("SELECT * FROM vw_orders_enriched", conn)
    cust = pd.read_sql_query("SELECT * FROM vw_customer_360", conn)
    cohort = pd.read_sql_query("""
        SELECT * FROM (
            SELECT
                a.cohort_month,
                s.cohort_users,
                ROUND(MAX(CASE WHEN a.cohort_index_month = 0 THEN a.active_users * 100.0 / s.cohort_users END), 1) AS M0,
                ROUND(MAX(CASE WHEN a.cohort_index_month = 1 THEN a.active_users * 100.0 / s.cohort_users END), 1) AS M1,
                ROUND(MAX(CASE WHEN a.cohort_index_month = 2 THEN a.active_users * 100.0 / s.cohort_users END), 1) AS M2,
                ROUND(MAX(CASE WHEN a.cohort_index_month = 3 THEN a.active_users * 100.0 / s.cohort_users END), 1) AS M3,
                ROUND(MAX(CASE WHEN a.cohort_index_month = 4 THEN a.active_users * 100.0 / s.cohort_users END), 1) AS M4,
                ROUND(MAX(CASE WHEN a.cohort_index_month = 5 THEN a.active_users * 100.0 / s.cohort_users END), 1) AS M5,
                ROUND(MAX(CASE WHEN a.cohort_index_month = 6 THEN a.active_users * 100.0 / s.cohort_users END), 1) AS M6
            FROM (
                SELECT cohort_month, cohort_index_month, COUNT(DISTINCT customer_id) AS active_users
                FROM vw_orders_enriched WHERE cohort_index_month BETWEEN 0 AND 6
                GROUP BY cohort_month, cohort_index_month
            ) a
            JOIN (
                SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_users
                FROM vw_orders_enriched WHERE cohort_index_month = 0
                GROUP BY cohort_month
            ) s ON a.cohort_month = s.cohort_month
            GROUP BY a.cohort_month, s.cohort_users
            ORDER BY a.cohort_month
        )
    """, conn)
    campaigns = pd.read_sql_query("SELECT * FROM fact_campaigns", conn)
    conn.close()
    return orders, cust, cohort, campaigns


def engineer_features(orders: pd.DataFrame, cust: pd.DataFrame) -> pd.DataFrame:
    # Per-customer operational & behavioral features (NO recency_days leakage!)
    first_ord = (
        orders[orders["is_first_order"] == 1]
        .groupby("customer_id", as_index=False)
        .agg(
            first_order_disc_pct=("discount_pct", "first"),
            first_order_delayed=("is_delayed", "first"),
            first_order_cancelled=("order_status", lambda s: int((s == "Cancelled").any())),
            first_order_category=("category", "first"),
        )
    )
    extra = (
        orders.groupby("customer_id", as_index=False)
        .agg(
            cod_order_ratio=("payment_method", lambda s: float((s == "COD").mean())),
            cancel_rate=("order_status", lambda s: float((s == "Cancelled").mean())),
            return_rate=("order_status", lambda s: float((s == "Returned").mean())),
            avg_delivery_mins=("actual_delivery_mins", "mean"),
        )
    )
    df = cust.merge(first_ord, on="customer_id", how="left").merge(extra, on="customer_id", how="left")
    df["aov_inr"] = df["aov_inr"].fillna(0.0)
    df["avg_rating"] = df["avg_rating"].fillna(3.0)
    df["first_order_disc_pct"] = df["first_order_disc_pct"].fillna(0.0)
    df["first_order_delayed"] = df["first_order_delayed"].fillna(0)
    df["first_order_cancelled"] = df["first_order_cancelled"].fillna(0)
    df["first_order_category"] = df["first_order_category"].fillna("Fresh Produce")
    df["cod_order_ratio"] = df["cod_order_ratio"].fillna(0.0)
    df["cancel_rate"] = df["cancel_rate"].fillna(0.0)
    df["return_rate"] = df["return_rate"].fillna(0.0)
    df["avg_delivery_mins"] = df["avg_delivery_mins"].fillna(20.0)

    # Filter to cohorts with at least 60 days observation (signup <= 2026-09-30) -> all customers qualify
    return df


def train_and_evaluate(df: pd.DataFrame):
    num_cols = [
        "is_plus_member", "delay_rate_pct", "avg_discount_pct", "avg_rating",
        "total_complaints", "aov_inr", "first_order_disc_pct", "first_order_delayed",
        "first_order_cancelled", "cod_order_ratio", "cancel_rate", "return_rate",
        "avg_delivery_mins"
    ]
    cat_cols = ["city_tier", "acquisition_channel", "preferred_payment", "age_group", "first_order_category"]
    X = df[num_cols + cat_cols]
    y = df["is_churned"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ])

    lr_pipe = Pipeline([
        ("pre", pre),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    rf_pipe = Pipeline([
        ("pre", pre),
        ("clf", RandomForestClassifier(n_estimators=220, max_depth=8, random_state=42)),
    ])

    results = {}
    roc_data = {}
    for name, pipe in [("Logistic Regression", lr_pipe), ("Random Forest", rf_pipe)]:
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        prob = pipe.predict_proba(X_test)[:, 1]
        results[name] = {
            "accuracy": round(float(accuracy_score(y_test, pred)), 4),
            "precision": round(float(precision_score(y_test, pred)), 4),
            "recall": round(float(recall_score(y_test, pred)), 4),
            "f1": round(float(f1_score(y_test, pred)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, prob)), 4),
        }
        fpr, tpr, _ = roc_curve(y_test, prob)
        roc_data[name] = (fpr, tpr, results[name]["roc_auc"])

    # Pick best model by ROC-AUC
    best_name = max(results, key=lambda k: results[k]["roc_auc"])
    best_pipe = lr_pipe if best_name == "Logistic Regression" else rf_pipe

    # Score full customer base
    scored = df.copy()
    scored["churn_probability"] = np.round(best_pipe.predict_proba(X)[:, 1], 4)
    scored["risk_band"] = pd.cut(
        scored["churn_probability"],
        bins=[-0.01, 0.35, 0.65, 1.01],
        labels=["Low Risk", "Medium Risk", "High Risk"],
    )

    # Actionable business segment assignment for GenAI Win-Back Playbook
    def assign_action_seg(r):
        if r["risk_band"] == "Low Risk":
            return "Healthy / Retain"
        if r["delay_rate_pct"] >= 30 or r["avg_rating"] <= 2.6:
            return "Delayed-Delivery Detractors"
        if r["cod_order_ratio"] >= 0.6 and r["cancel_rate"] >= 0.15:
            return "COD Cancel-Prone"
        if r["lifetime_spend_inr"] >= df["lifetime_spend_inr"].quantile(0.65):
            return "At-Risk High-Value"
        if r["acquisition_channel"] in ["First-Order Discount Ad", "Cashback Promo"]:
            return "Discount Hunters"
        return "Hibernating Regulars"

    scored["winback_segment"] = scored.apply(assign_action_seg, axis=1)
    scored.to_csv(PROC_DIR / "scored_customers.csv", index=False)

    # Feature importances from Random Forest (always intuitive for slides!)
    rf_pre = rf_pipe.named_steps["pre"]
    rf_clf = rf_pipe.named_steps["clf"]
    feat_names = num_cols + list(
        rf_pre.named_transformers_["cat"].get_feature_names_out(cat_cols)
    )
    fi = (
        pd.DataFrame({"feature": feat_names, "importance": rf_clf.feature_importances_})
        .sort_values("importance", ascending=False)
        .head(12)
    )
    fi["label"] = (
        fi["feature"]
        .str.replace("preferred_payment_", "Payment: ")
        .str.replace("acquisition_channel_", "Acq: ")
        .str.replace("city_tier_", "City: ")
        .str.replace("first_order_category_", "1st Cat: ")
        .str.replace("_", " ")
        .str.title()
    )
    fi.to_csv(PROC_DIR / "feature_importance.csv", index=False)

    return scored, results, best_name, roc_data, fi


def make_charts(orders, scored, cohort, roc_data, fi, campaigns):
    # Chart 1: Monthly Cohort Retention Heatmap
    c_heat = cohort.set_index("cohort_month")[["M0", "M1", "M2", "M3", "M4", "M5", "M6"]].head(12)
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    sns.heatmap(
        c_heat, annot=True, fmt=".0f", cmap="YlGnBu", linewidths=0.6,
        cbar_kws={"label": "Retention Rate (%)"}, ax=ax, vmin=0, vmax=100
    )
    ax.set_title("Monthly Cohort Retention Heatmap (M0 to M6, %)", pad=12, color=NAVY)
    ax.set_ylabel("Signup Cohort Month")
    ax.set_xlabel("Months Since First Order")
    plt.tight_layout()
    fig.savefig(CHART_DIR / "01_cohort_retention_heatmap.png", dpi=180)
    plt.close(fig)

    # Chart 2: Churn Rate by Acquisition Channel
    acq = (
        scored.groupby("acquisition_channel", as_index=False)
        .agg(churn_pct=("is_churned", lambda s: s.mean() * 100), n=("customer_id", "count"))
        .sort_values("churn_pct", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    cols = [RED if v >= acq["churn_pct"].mean() else TEAL for v in acq["churn_pct"]]
    bars = ax.barh(acq["acquisition_channel"], acq["churn_pct"], color=cols)
    for b, v in zip(bars, acq["churn_pct"]):
        ax.text(v + 0.8, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontweight="bold", color=NAVY)
    ax.axvline(acq["churn_pct"].mean(), color=NAVY, linestyle="--", linewidth=1.1, label=f"Avg: {acq['churn_pct'].mean():.1f}%")
    ax.set_xlim(0, acq["churn_pct"].max() * 1.18)
    ax.set_title("Customer Churn Rate by Acquisition Channel", pad=12, color=NAVY)
    ax.set_xlabel("Churn Rate (%)")
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig(CHART_DIR / "02_churn_by_acquisition.png", dpi=180)
    plt.close(fig)

    # Chart 3: Payment Method (UPI vs COD) & City Tier Cancellation Rate
    pm = (
        orders.groupby(["city_tier", "payment_method"], as_index=False)
        .agg(cancel_pct=("order_status", lambda s: (s == "Cancelled").mean() * 100))
    )
    piv = pm.pivot(index="payment_method", columns="city_tier", values="cancel_pct")
    fig, ax = plt.subplots(figsize=(10, 4.8))
    piv.plot(kind="bar", ax=ax, color=[SAP_BLUE, TEAL, AMBER], width=0.72)
    ax.set_title("Order Cancellation Rate (%) — Payment Method × City Tier", pad=12, color=NAVY)
    ax.set_ylabel("Cancellation Rate (%)")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend(title="City Tier")
    plt.tight_layout()
    fig.savefig(CHART_DIR / "03_payment_city_cancellation.png", dpi=180)
    plt.close(fig)

    # Chart 4: Delivery Delay SLA Impact
    orders_d = orders.copy()
    orders_d["sla_bucket"] = np.where(
        orders_d["actual_delivery_mins"] <= orders_d["promised_sla_mins"] + 2, "On-Time",
        np.where(orders_d["actual_delivery_mins"] <= orders_d["promised_sla_mins"] + 12, "Slight Delay (3-12m)",
                 "Severe Delay (>12m)")
    )
    order_seq = ["On-Time", "Slight Delay (3-12m)", "Severe Delay (>12m)"]
    da = (
        orders_d.groupby("sla_bucket")
        .agg(
            cancel_pct=("order_status", lambda s: (s == "Cancelled").mean() * 100),
            avg_rating=("customer_rating", "mean"),
        )
        .reindex(order_seq)
    )
    fig, ax1 = plt.subplots(figsize=(9.5, 4.7))
    x = np.arange(len(da))
    b = ax1.bar(x, da["cancel_pct"], width=0.5, color=[GREEN, AMBER, RED], label="Cancellation Rate (%)")
    for i, v in enumerate(da["cancel_pct"]):
        ax1.text(i, v + 0.8, f"{v:.1f}%", ha="center", fontweight="bold", color=NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(order_seq)
    ax1.set_ylabel("Cancellation Rate (%)", color=NAVY)
    ax1.set_ylim(0, da["cancel_pct"].max() * 1.25)

    ax2 = ax1.twinx()
    ax2.plot(x, da["avg_rating"], color=SAP_BLUE, marker="o", linewidth=2.5, markersize=8, label="Avg Rating (1–5)")
    for i, r in enumerate(da["avg_rating"]):
        ax2.text(
            i, r + 0.16, f"{r:.2f}★", ha="center", fontweight="bold", color=SAP_BLUE,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.88),
        )
    ax2.set_ylabel("Average Customer Rating (1–5)", color=SAP_BLUE)
    ax2.set_ylim(1.0, 5.2)

    ax1.set_title("Impact of Delivery Delay on Cancellation Rate & Rating", pad=12, color=NAVY)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="upper left")
    plt.tight_layout()
    fig.savefig(CHART_DIR / "04_delivery_sla_impact.png", dpi=180)
    plt.close(fig)

    # Chart 5: Category Cancellation & Return Rates
    cat = (
        orders.groupby("category", as_index=False)
        .agg(
            cancel_pct=("order_status", lambda s: (s == "Cancelled").mean() * 100),
            return_pct=("order_status", lambda s: (s == "Returned").mean() * 100),
        )
        .sort_values("cancel_pct", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    y_pos = np.arange(len(cat))
    ax.barh(y_pos, cat["cancel_pct"], color=RED, height=0.55, label="Cancellation Rate %")
    ax.barh(y_pos, cat["return_pct"], left=cat["cancel_pct"], color=AMBER, height=0.55, label="Return Rate %")
    for i, (cp, rp) in enumerate(zip(cat["cancel_pct"], cat["return_pct"])):
        ax.text(cp + rp + 0.4, i, f"{cp + rp:.1f}%", va="center", fontsize=9, fontweight="bold", color=NAVY)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(cat["category"])
    ax.set_xlabel("Share of Orders (%)")
    ax.set_title("Cancellation & Return Rates by Product Category", pad=12, color=NAVY)
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig(CHART_DIR / "05_category_cancellations.png", dpi=180)
    plt.close(fig)

    # Chart 6: ML Model Performance (ROC Curves + Feature Importance)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.0))
    for name, (fpr, tpr, auc) in roc_data.items():
        col = SAP_BLUE if "Random" in name else TEAL
        ax1.plot(fpr, tpr, color=col, linewidth=2.4, label=f"{name} (AUC = {auc:.3f})")
    ax1.plot([0, 1], [0, 1], "--", color="#999999", linewidth=1.1, label="Random Baseline")
    ax1.set_title("Churn Model ROC Curve Comparison", color=NAVY)
    ax1.set_xlabel("False Positive Rate")
    ax1.set_ylabel("True Positive Rate")
    ax1.legend(loc="lower right")
    ax1.grid(True, linestyle="--", alpha=0.5)

    fi_plot = fi.sort_values("importance", ascending=True).tail(10)
    ax2.barh(fi_plot["label"], fi_plot["importance"], color=SAP_BLUE)
    ax2.set_title("Top 10 Churn Risk Drivers (Random Forest)", color=NAVY)
    ax2.set_xlabel("Feature Importance")
    ax2.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout(w_pad=2.4)
    fig.savefig(CHART_DIR / "06_churn_model_roc_features.png", dpi=180)
    plt.close(fig)

    # Chart 7: Customer Risk Segments & Revenue at Risk (INR)
    wb_seg = (
        scored[scored["winback_segment"] != "Healthy / Retain"]
        .groupby("winback_segment", as_index=False)
        .agg(customers=("customer_id", "count"), rev_at_risk=("lifetime_spend_inr", "sum"))
        .sort_values("rev_at_risk", ascending=True)
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.7))
    ax1.barh(wb_seg["winback_segment"], wb_seg["customers"], color=PURPLE)
    ax1.set_title("Medium/High-Risk Customers by Win-Back Segment", color=NAVY)
    ax1.set_xlabel("Customer Count")
    ax1.grid(axis="x", linestyle="--", alpha=0.5)

    ax2.barh(wb_seg["winback_segment"], wb_seg["rev_at_risk"] / 1e5, color=AMBER)
    ax2.set_title("Historical Revenue at Risk (₹ Lakhs)", color=NAVY)
    ax2.set_xlabel("Revenue at Risk (₹ Lakhs)")
    ax2.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout(w_pad=2.4)
    fig.savefig(CHART_DIR / "07_winback_segments_risk.png", dpi=180)
    plt.close(fig)

    # Chart 8: Retention Campaign Budget vs Expected Revenue Saved (SAC Planning View)
    camp = (
        campaigns[campaigns["version"] == "Budget"]
        .groupby("target_segment", as_index=False)
        .agg(budget=("campaign_budget_inr", "sum"), saved=("expected_revenue_saved_inr", "sum"))
    )
    camp["roi_x"] = camp["saved"] / camp["budget"]
    camp = camp.sort_values("saved", ascending=False)
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    x = np.arange(len(camp))
    w = 0.36
    ax.bar(x - w / 2, camp["budget"] / 1e5, width=w, color="#9EB8D9", label="Planned Campaign Budget (₹L)")
    ax.bar(x + w / 2, camp["saved"] / 1e5, width=w, color=GREEN, label="Expected Revenue Saved (₹L)")
    for i, roi in enumerate(camp["roi_x"]):
        top = max(camp.iloc[i]["budget"], camp.iloc[i]["saved"]) / 1e5
        ax.text(i, top + 0.18, f"{roi:.1f}× ROI", ha="center", fontweight="bold", color=GREEN, fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(camp["target_segment"], rotation=12, ha="right")
    ax.set_ylabel("₹ Lakhs")
    ax.set_ylim(0, camp["saved"].max() / 1e5 * 1.25)
    ax.set_title("2027 Retention Campaign Budget vs. Expected Revenue Saved (SAC Plan)", pad=12, color=NAVY)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    fig.savefig(CHART_DIR / "08_campaign_budget_roi.png", dpi=180)
    plt.close(fig)


def build_sac_import(scored: pd.DataFrame, campaigns: pd.DataFrame):
    # Flat planning CSV tailored for SAP Analytics Cloud (SAC)
    sac_camp = campaigns.copy()
    sac_camp["net_impact_inr"] = sac_camp["expected_revenue_saved_inr"] - sac_camp["campaign_budget_inr"]
    sac_camp["roi_pct"] = (sac_camp["net_impact_inr"] / sac_camp["campaign_budget_inr"] * 100).round(1)
    sac_camp.to_csv(PROC_DIR / "sac_churn_planning_model.csv", index=False)


def write_genai_playbook(scored: pd.DataFrame, campaigns: pd.DataFrame):
    seg_counts = scored["winback_segment"].value_counts().to_dict()
    playbook = f"""# GenAI Personalized Win-Back Campaign Playbook

> *Auto-generated campaign copy tailored to each high-risk quick-commerce segment, simulating an LLM marketing copilot connected to the Churn Scoring Model.*

---

## 1. Delayed-Delivery Detractors (`{seg_counts.get('Delayed-Delivery Detractors', 0):,}` customers)
- **Root Cause:** Experienced ≥30% late deliveries or gave ratings ≤2.6★.
- **Recommended Offer:** Instant ₹100 apology credit + 3 free Express Priority deliveries (no minimum order).
- **WhatsApp / Push Copy:**
  > *"We owe you a faster run! 🙏 Your last delivery wasn't up to our 15-min promise. We've added **₹100 instant credit** + **3 FREE Priority Deliveries** to your wallet. Tap to give us another shot today!"*
- **Email Subject Line:** `Sorry for the wait — ₹100 credit is waiting in your cart`

---

## 2. COD Cancel-Prone (`{seg_counts.get('COD Cancel-Prone', 0):,}` customers)
- **Root Cause:** High Cash-on-Delivery usage paired with ≥15% cancellation rate.
- **Recommended Offer:** ₹60 instant discount exclusively on **UPI / Prepaid** orders above ₹299.
- **WhatsApp / Push Copy:**
  > *"Skip the cash hassle & save instantly! ⚡ Pay with **UPI** on your next order above ₹299 and unlock **₹60 OFF** + zero handling fee. Smooth 10-min doorstep drop guaranteed."*
- **Email Subject Line:** `Switch to UPI & unlock ₹60 instant off on your next order`

---

## 3. At-Risk High-Value (`{seg_counts.get('At-Risk High-Value', 0):,}` customers)
- **Root Cause:** Top-35% lifetime spenders whose repeat frequency is cooling off.
- **Recommended Offer:** Complimentary **3-Month Plus Membership** (free delivery + early deals) + ₹150 basket voucher.
- **WhatsApp / Push Copy:**
  > *"You're one of our favorite shoppers! ⭐ We miss seeing you — here's a **FREE 3-month Plus Pass** (unlimited free delivery) + **₹150 off** your next restock. Valid for 7 days."*
- **Email Subject Line:** `VIP Unlock: Your FREE 3-month Plus Membership is ready`

---

## 4. Discount Hunters (`{seg_counts.get('Discount Hunters', 0):,}` customers)
- **Root Cause:** Acquired via first-order discount/cashback ads; dropped off once prices normalized.
- **Recommended Offer:** **Streak Reward** (not a flat one-off coupon!) — save ₹40 on Order 1, ₹60 on Order 2, ₹100 on Order 3 within 14 days.
- **WhatsApp / Push Copy:**
  > *"Turn your weekly essentials into bigger savings! 🎯 Complete a 3-order streak this fortnight to unlock **₹200 in total rewards** on milk, veggies & snacks. Start with ₹40 OFF today."*
- **Email Subject Line:** `Unlock ₹200 with our 3-Order Weekly Essentials Streak`

---

## 5. Hibernating Regulars (`{seg_counts.get('Hibernating Regulars', 0):,}` customers)
- **Root Cause:** Previously ordered steadily but paused for >60 days without strong complaint flags.
- **Recommended Offer:** Low-cost ₹50 "Welcome Back" coupon on top repeat categories (*Dairy & Bakery* / *Fresh Produce*).
- **WhatsApp / Push Copy:**
  > *"Running low on milk, veggies, or coffee? ☕ Fresh stock is 12 mins away! Enjoy **₹50 OFF** your welcome-back basket (min ₹249). Tap to reorder your favorites in 1 click."*
- **Email Subject Line:** `Your pantry favorites miss you — ₹50 OFF inside`
"""
    (OUT_DIR / "genai_winback_playbook.md").write_text(playbook, encoding="utf-8")


def main():
    print("Running Churn Prediction ML pipeline, EDA & chart generation...")
    orders, cust, cohort, campaigns = load_data()
    df = engineer_features(orders, cust)
    scored, results, best_name, roc_data, fi = train_and_evaluate(df)
    make_charts(orders, scored, cohort, roc_data, fi, campaigns)
    build_sac_import(scored, campaigns)
    write_genai_playbook(scored, campaigns)

    # Save KPI JSON for PPTX & PDF generators
    cod_c = float((orders[orders["payment_method"] == "COD"]["order_status"] == "Cancelled").mean() * 100)
    upi_c = float((orders[orders["payment_method"] == "UPI"]["order_status"] == "Cancelled").mean() * 100)
    disc_churn = float(scored[scored["acquisition_channel"] == "First-Order Discount Ad"]["is_churned"].mean() * 100)
    org_churn = float(scored[scored["acquisition_channel"] == "Organic Search"]["is_churned"].mean() * 100)
    plus_churn = float(scored[scored["is_plus_member"] == 1]["is_churned"].mean() * 100)
    non_plus_churn = float(scored[scored["is_plus_member"] == 0]["is_churned"].mean() * 100)
    del_c = float((orders[orders["is_delayed"] == 1]["order_status"] == "Cancelled").mean() * 100)
    on_c = float((orders[orders["is_delayed"] == 0]["order_status"] == "Cancelled").mean() * 100)
    m1_ret = float(cohort["M1"].mean())
    m3_ret = float(cohort["M3"].mean())
    b_camp = campaigns[campaigns["version"] == "Budget"]
    tot_budget = float(b_camp["campaign_budget_inr"].sum())
    tot_saved = float(b_camp["expected_revenue_saved_inr"].sum())
    hr_df = scored[scored["risk_band"] == "High Risk"]

    kpi = {
        "total_customers": int(len(scored)),
        "total_orders": int(len(orders)),
        "total_gmv_inr": round(float(orders["gross_order_value_inr"].sum()), 0),
        "total_net_rev_inr": round(float(orders[orders["order_status"] == "Delivered"]["net_order_value_inr"].sum()), 0),
        "overall_churn_pct": round(float(scored["is_churned"].mean() * 100), 1),
        "overall_cancel_pct": round(float((orders["order_status"] == "Cancelled").mean() * 100), 1),
        "overall_delay_pct": round(float(orders["is_delayed"].mean() * 100), 1),
        "m1_avg_retention_pct": round(m1_ret, 1),
        "m3_avg_retention_pct": round(m3_ret, 1),
        "cod_cancel_pct": round(cod_c, 1),
        "upi_cancel_pct": round(upi_c, 1),
        "discount_acq_churn_pct": round(disc_churn, 1),
        "organic_acq_churn_pct": round(org_churn, 1),
        "plus_churn_pct": round(plus_churn, 1),
        "non_plus_churn_pct": round(non_plus_churn, 1),
        "delayed_cancel_pct": round(del_c, 1),
        "ontime_cancel_pct": round(on_c, 1),
        "high_risk_customers": int(len(hr_df)),
        "revenue_at_risk_inr": round(float(scored[scored["risk_band"] != "Low Risk"]["lifetime_spend_inr"].sum()), 0),
        "campaign_budget_inr": round(tot_budget, 0),
        "campaign_saved_inr": round(tot_saved, 0),
        "campaign_roi_x": round(tot_saved / tot_budget, 2),
        "best_model": best_name,
        "model_metrics": results,
    }
    (PROC_DIR / "kpi_summary.json").write_text(json.dumps(kpi, indent=2), encoding="utf-8")

    print(f"  Best Model: {best_name} | Metrics: {results[best_name]}")
    print(f"  Churn: {kpi['overall_churn_pct']}% | COD Cancel: {kpi['cod_cancel_pct']}% vs UPI: {kpi['upi_cancel_pct']}%")
    print(f"  Saved 8 charts -> {CHART_DIR}")


if __name__ == "__main__":
    main()
