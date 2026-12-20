"""
01_generate_data.py
-------------------
Generates a realistic Indian E-Commerce / Quick-Commerce dataset modeled after
platforms like Blinkit, Swiggy Instamart, Zepto, and Myntra (June 2025 - Nov 2026).

Outputs (data/raw/):
    - dim_customer.csv      (4,000 customers across Tier 1/2/3 Indian cities)
    - dim_product.csv       (7 quick-commerce categories, 28 SKUs)
    - fact_orders.csv       (~26,000+ orders with UPI/COD/Card/Wallet, SLA, ratings, status)
    - fact_campaigns.csv    (Actual & Planned retention campaign budgets for SAC Planning)
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = pd.Timestamp("2025-06-01")
END_DATE = pd.Timestamp("2026-11-30")
SNAPSHOT_DATE = pd.Timestamp("2026-12-01")


def build_dim_product() -> pd.DataFrame:
    items = [
        # (id, name, category, avg_price_inr, margin_pct, repeat_affinity, cancel_risk)
        ("SKU-01", "Farm Fresh Vegetables Pack", "Fresh Produce", 240, 0.22, 1.45, 0.08),
        ("SKU-02", "Seasonal Fruit Basket", "Fresh Produce", 320, 0.25, 1.25, 0.09),
        ("SKU-03", "Exotic Salad Greens", "Fresh Produce", 290, 0.30, 1.05, 0.11),
        ("SKU-04", "Fresh Coriander & Herbs Combo", "Fresh Produce", 120, 0.28, 1.50, 0.07),
        ("SKU-05", "A2 Milk 1L + Curd Combo", "Dairy & Bakery", 185, 0.19, 1.65, 0.04),
        ("SKU-06", "Multigrain Bread & Butter", "Dairy & Bakery", 210, 0.21, 1.55, 0.03),
        ("SKU-07", "Greek Yogurt & Paneer Pack", "Dairy & Bakery", 275, 0.24, 1.35, 0.05),
        ("SKU-08", "Fresh Croissants (4 pc)", "Dairy & Bakery", 260, 0.32, 1.15, 0.06),
        ("SKU-09", "Artisan Masala Chips Bundle", "Snacks & Beverages", 195, 0.31, 1.35, 0.03),
        ("SKU-10", "Cold Brew Coffee (Pack of 4)", "Snacks & Beverages", 380, 0.36, 1.25, 0.04),
        ("SKU-11", "Sparkling Juice & Cola Party", "Snacks & Beverages", 310, 0.27, 1.20, 0.04),
        ("SKU-12", "Roasted Dry Fruits 500g", "Snacks & Beverages", 540, 0.33, 0.95, 0.05),
        ("SKU-13", "Hydrating Face Wash & SPF", "Personal Care", 620, 0.42, 0.85, 0.06),
        ("SKU-14", "Herbal Shampoo & Conditioner", "Personal Care", 490, 0.38, 0.80, 0.05),
        ("SKU-15", "Men's Grooming Essentials Kit", "Personal Care", 740, 0.40, 0.72, 0.07),
        ("SKU-16", "Oral Care Family Combo", "Personal Care", 330, 0.34, 0.95, 0.03),
        ("SKU-17", "Liquid Detergent 2L Refill", "Household Essentials", 460, 0.26, 1.05, 0.04),
        ("SKU-18", "Dishwash Gel & Scrub Pack", "Household Essentials", 285, 0.29, 1.10, 0.03),
        ("SKU-19", "Kitchen Towels & Foil Roll", "Household Essentials", 350, 0.31, 1.00, 0.04),
        ("SKU-20", "Surface Disinfectant Twin Pack", "Household Essentials", 410, 0.30, 0.92, 0.05),
        ("SKU-21", "Fast Charger 65W USB-C", "Quick Electronics", 1290, 0.35, 0.45, 0.14),
        ("SKU-22", "Wireless Earbuds Lite", "Quick Electronics", 1690, 0.32, 0.40, 0.17),
        ("SKU-23", "AA/AAA Batteries & Power Strip", "Quick Electronics", 590, 0.34, 0.65, 0.09),
        ("SKU-24", "Braided Lightning/USB Cable", "Quick Electronics", 450, 0.42, 0.55, 0.11),
        ("SKU-25", "Baby Diapers Mega Pack", "Baby & Wellness", 890, 0.28, 1.15, 0.06),
        ("SKU-26", "Electrolyte & Protein Bars", "Baby & Wellness", 520, 0.35, 1.10, 0.05),
        ("SKU-27", "Multivitamin Gummies (60s)", "Baby & Wellness", 680, 0.44, 0.85, 0.06),
        ("SKU-28", "First-Aid & Thermometer Kit", "Baby & Wellness", 760, 0.37, 0.50, 0.08),
    ]
    return pd.DataFrame(
        items,
        columns=[
            "product_id", "product_name", "category", "avg_price_inr",
            "margin_pct", "repeat_affinity", "base_cancel_risk"
        ],
    )


def build_dim_customer(n_customers: int = 4000) -> pd.DataFrame:
    city_meta = [
        ("Mumbai", "Tier 1", "Maharashtra", 0.16),
        ("Bengaluru", "Tier 1", "Karnataka", 0.16),
        ("Delhi NCR", "Tier 1", "Delhi", 0.15),
        ("Hyderabad", "Tier 1", "Telangana", 0.09),
        ("Pune", "Tier 2", "Maharashtra", 0.09),
        ("Ahmedabad", "Tier 2", "Gujarat", 0.08),
        ("Jaipur", "Tier 2", "Rajasthan", 0.07),
        ("Kochi", "Tier 2", "Kerala", 0.05),
        ("Indore", "Tier 3", "Madhya Pradesh", 0.045),
        ("Lucknow", "Tier 3", "Uttar Pradesh", 0.045),
        ("Surat", "Tier 3", "Gujarat", 0.035),
        ("Nagpur", "Tier 3", "Maharashtra", 0.025),
    ]
    cities = [c[0] for c in city_meta]
    city_probs = np.array([c[3] for c in city_meta])
    city_probs = city_probs / city_probs.sum()
    tier_map = {c[0]: c[1] for c in city_meta}
    state_map = {c[0]: c[2] for c in city_meta}

    acq_channels = [
        "First-Order Discount Ad",
        "Cashback Promo",
        "Organic Search",
        "Referral",
        "Influencer Campaign",
    ]
    acq_probs = [0.34, 0.22, 0.18, 0.16, 0.10]

    # Signup months spread across Jun 2025 – Aug 2026 (at least 3 months observation)
    signup_months = pd.date_range("2025-06-01", "2026-08-01", freq="MS")
    sm_probs = np.linspace(1.0, 1.35, len(signup_months))
    sm_probs = sm_probs / sm_probs.sum()

    rows = []
    for i in range(1, n_customers + 1):
        city = rng.choice(cities, p=city_probs)
        tier = tier_map[city]
        state = state_map[city]
        acq = rng.choice(acq_channels, p=acq_probs)

        # Tier drives payment method preference (Tier 1 heavy UPI; Tier 2/3 more COD)
        if tier == "Tier 1":
            pm_probs = [0.56, 0.16, 0.18, 0.10]
        elif tier == "Tier 2":
            pm_probs = [0.44, 0.32, 0.14, 0.10]
        else:
            pm_probs = [0.33, 0.48, 0.10, 0.09]
        pref_pay = rng.choice(
            ["UPI", "COD", "Credit/Debit Card", "Digital Wallet"], p=pm_probs
        )

        age_group = rng.choice(["18-24", "25-34", "35-44", "45+"], p=[0.28, 0.42, 0.20, 0.10])
        s_month = pd.Timestamp(rng.choice(signup_months, p=sm_probs))
        s_day = int(rng.integers(1, s_month.days_in_month + 1))
        signup_date = s_month + pd.Timedelta(days=s_day - 1)
        membership = 1 if rng.random() < (0.34 if acq in ["Organic Search", "Referral"] else 0.12) else 0

        rows.append((
            f"CUST-{i:05d}",
            signup_date.strftime("%Y-%m-%d"),
            signup_date.strftime("%Y-%m"),
            city,
            tier,
            state,
            acq,
            pref_pay,
            age_group,
            membership,
        ))

    return pd.DataFrame(
        rows,
        columns=[
            "customer_id", "signup_date", "cohort_month", "city", "city_tier",
            "state", "acquisition_channel", "preferred_payment", "age_group", "is_plus_member"
        ],
    )


def build_fact_orders(dim_cust: pd.DataFrame, dim_prod: pd.DataFrame) -> pd.DataFrame:
    """
    Generate realistic order histories reflecting Indian quick-commerce churn patterns:
      - Discount/cashback-acquired customers have higher post-M1 drop-off
      - COD orders cancel ~2.4x more often than UPI
      - Delivery SLA delays > 10 mins trigger cancellations, low ratings, and churn
      - Plus members and Organic/Referral users show strong repeat frequency
    """
    prod_weights = dim_prod["repeat_affinity"].values
    prod_weights = prod_weights / prod_weights.sum()

    order_rows = []
    oid = 100001
    for _, c in dim_cust.iterrows():
        cid = c["customer_id"]
        signup = pd.Timestamp(c["signup_date"])
        tier = c["city_tier"]
        acq = c["acquisition_channel"]
        pref_pay = c["preferred_payment"]
        is_plus = int(c["is_plus_member"])

        # Base retention propensity (latent score)
        prop = 0.56
        if acq in ["Organic Search", "Referral"]:
            prop += 0.22
        elif acq == "First-Order Discount Ad":
            prop -= 0.20
        elif acq == "Cashback Promo":
            prop -= 0.13
        if is_plus:
            prop += 0.24
        if pref_pay == "UPI":
            prop += 0.08
        elif pref_pay == "COD":
            prop -= 0.14
        if tier == "Tier 1":
            prop += 0.05
        elif tier == "Tier 3":
            prop -= 0.06

        # Decide if customer churns early vs stays active
        latent_churn = rng.random() > np.clip(prop, 0.12, 0.92)
        if latent_churn:
            # Drop off after 1-3 orders (classic discount-hunter pattern)
            max_orders = int(rng.choice([1, 2, 3, 4], p=[0.42, 0.28, 0.18, 0.12]))
            gap_mean = 16
        else:
            months_avail = max(1, (END_DATE - signup).days / 30.0)
            base_rate = rng.uniform(0.9, 2.2) if is_plus else rng.uniform(0.55, 1.35)
            max_orders = max(2, min(28, int(round(months_avail * base_rate))))
            gap_mean = max(7, int((END_DATE - signup).days / (max_orders + 0.5)))

        curr_date = signup + pd.Timedelta(days=int(rng.integers(0, 3)))
        bad_delivery_streak = 0

        for k in range(max_orders):
            if curr_date > END_DATE:
                break

            p_idx = int(rng.choice(len(dim_prod), p=prod_weights))
            prod = dim_prod.iloc[p_idx]

            # Payment method (80% preferred, 20% switch)
            if rng.random() < 0.80:
                pay_method = pref_pay
            else:
                pay_method = rng.choice(["UPI", "COD", "Credit/Debit Card", "Digital Wallet"], p=[0.50, 0.24, 0.16, 0.10])

            qty = int(rng.choice([1, 2, 3, 4], p=[0.46, 0.30, 0.16, 0.08]))
            gross_val = round(float(prod["avg_price_inr"]) * qty * rng.uniform(0.92, 1.08), 2)

            # Heavy discount on first 1-2 orders for discount/cashback channels
            is_first_order = 1 if k == 0 else 0
            if is_first_order and acq in ["First-Order Discount Ad", "Cashback Promo"]:
                disc_pct = float(rng.choice([0.25, 0.30, 0.40, 0.50], p=[0.25, 0.35, 0.25, 0.15]))
            elif k == 1 and acq in ["First-Order Discount Ad", "Cashback Promo"]:
                disc_pct = float(rng.choice([0.10, 0.15, 0.20, 0.25], p=[0.30, 0.30, 0.25, 0.15]))
            else:
                disc_pct = float(rng.choice([0.0, 0.05, 0.10, 0.15], p=[0.48, 0.25, 0.18, 0.09]))

            disc_amt = round(min(gross_val * 0.5, gross_val * disc_pct), 2)
            net_val = round(gross_val - disc_amt, 2)
            cogs = round(gross_val * (1.0 - float(prod["margin_pct"])), 2)
            est_profit = round(net_val - cogs, 2)

            # Quick-commerce delivery SLA (mins)
            sla_mins = 15 if tier == "Tier 1" else (22 if tier == "Tier 2" else 30)
            # Peak delay probability higher in Tier 3, Quick Electronics, or latent churners
            delay_prob = 0.14 if tier == "Tier 1" else (0.22 if tier == "Tier 2" else 0.30)
            if prod["category"] == "Quick Electronics":
                delay_prob += 0.10
            if latent_churn:
                delay_prob += 0.09
            if rng.random() < delay_prob:
                delay_mins = int(rng.integers(6, 38))
            else:
                delay_mins = int(rng.integers(-4, 4))
            actual_mins = max(7, sla_mins + delay_mins)
            is_delayed = 1 if actual_mins > sla_mins + 5 else 0
            if is_delayed:
                bad_delivery_streak += 1

            # Cancellation / Return logic
            cancel_p = float(prod["base_cancel_risk"])
            if pay_method == "COD":
                cancel_p += 0.095
            if is_delayed:
                cancel_p += 0.14
            if actual_mins > sla_mins + 18:
                cancel_p += 0.10
            if acq == "First-Order Discount Ad" and k >= 1:
                cancel_p += 0.03

            r_stat = rng.random()
            if r_stat < cancel_p:
                status = "Cancelled"
            elif r_stat < cancel_p + (0.045 if prod["category"] in ["Quick Electronics", "Fresh Produce"] else 0.02):
                status = "Returned"
            else:
                status = "Delivered"

            # Customer Rating (1-5)
            if status == "Cancelled":
                rating = int(rng.choice([1, 2], p=[0.65, 0.35]))
            elif status == "Returned":
                rating = int(rng.choice([1, 2, 3], p=[0.35, 0.40, 0.25]))
            elif is_delayed:
                rating = int(rng.choice([2, 3, 4], p=[0.35, 0.45, 0.20]))
            else:
                rating = int(rng.choice([3, 4, 5], p=[0.10, 0.38, 0.52]))

            # Ticket / support complaint flag
            has_complaint = 1 if (rating <= 2 and rng.random() < 0.58) else (1 if rng.random() < 0.03 else 0)

            order_rows.append((
                f"ORD-{oid}",
                curr_date.strftime("%Y-%m-%d"),
                curr_date.strftime("%Y-%m"),
                cid,
                prod["product_id"],
                qty,
                pay_method,
                gross_val,
                round(disc_pct, 3),
                disc_amt,
                net_val,
                cogs,
                est_profit if status == "Delivered" else round(-45.0, 2),  # reverse logistics cost
                sla_mins,
                actual_mins,
                is_delayed,
                status,
                rating,
                has_complaint,
                is_first_order,
            ))
            oid += 1

            # If churned after bad experience streak, stop ordering early
            if latent_churn and bad_delivery_streak >= 2 and k >= 0:
                break

            step_days = max(2, int(rng.exponential(gap_mean)))
            curr_date = curr_date + pd.Timedelta(days=step_days)

    cols = [
        "order_id", "order_date", "order_month", "customer_id", "product_id",
        "quantity", "payment_method", "gross_order_value_inr", "discount_pct",
        "discount_amount_inr", "net_order_value_inr", "cogs_inr", "net_profit_inr",
        "promised_sla_mins", "actual_delivery_mins", "is_delayed", "order_status",
        "customer_rating", "support_complaint", "is_first_order"
    ]
    return pd.DataFrame(order_rows, columns=cols)


def build_fact_campaigns() -> pd.DataFrame:
    """Retention campaign planning budgets by City Tier, Segment & Version (for SAC Planning)."""
    segments = [
        ("At-Risk High-Value", 180, 0.34),
        ("Discount Hunters", 95, 0.19),
        ("COD Cancel-Prone", 120, 0.24),
        ("Delayed-Delivery Detractors", 150, 0.38),
        ("Hibernating Regulars", 110, 0.21),
    ]
    tiers = [
        ("Tier 1", 1.35),
        ("Tier 2", 0.90),
        ("Tier 3", 0.65),
    ]
    rows = []
    for version, mult in [("Actual", 1.0), ("Budget", 1.15), ("Forecast", 1.25)]:
        for tier, t_w in tiers:
            for seg, inc_inr, save_rate in segments:
                target_users = int(round(120 * t_w * mult))
                budget_inr = round(target_users * inc_inr, 0)
                est_retained = int(round(target_users * save_rate))
                est_rev_saved = round(est_retained * (1650 * (1.2 if tier == "Tier 1" else 0.95)), 0)
                rows.append((
                    2026 if version == "Actual" else 2027,
                    version,
                    tier,
                    seg,
                    target_users,
                    inc_inr,
                    budget_inr,
                    save_rate,
                    est_retained,
                    est_rev_saved,
                ))
    return pd.DataFrame(
        rows,
        columns=[
            "plan_year", "version", "city_tier", "target_segment",
            "targeted_customers", "incentive_per_user_inr", "campaign_budget_inr",
            "expected_save_rate", "expected_retained_customers", "expected_revenue_saved_inr"
        ],
    )


def main():
    print("Generating Indian Quick-Commerce Churn & Retention dataset...")
    dim_prod = build_dim_product()
    dim_cust = build_dim_customer(4000)
    fact_orders = build_fact_orders(dim_cust, dim_prod)
    fact_campaigns = build_fact_campaigns()

    dim_prod.to_csv(RAW_DIR / "dim_product.csv", index=False)
    dim_cust.to_csv(RAW_DIR / "dim_customer.csv", index=False)
    fact_orders.to_csv(RAW_DIR / "fact_orders.csv", index=False)
    fact_campaigns.to_csv(RAW_DIR / "fact_campaigns.csv", index=False)

    print(f"  dim_product:    {len(dim_prod):>6,} rows")
    print(f"  dim_customer:   {len(dim_cust):>6,} rows")
    print(f"  fact_orders:    {len(fact_orders):>6,} rows | GMV: INR {fact_orders['gross_order_value_inr'].sum():,.0f}")
    print(f"  fact_campaigns: {len(fact_campaigns):>6,} rows")
    print("  Cancel rate:   "
          f"{(fact_orders['order_status'] == 'Cancelled').mean() * 100:.2f}% | "
          f"Delay rate: {fact_orders['is_delayed'].mean() * 100:.2f}%")


if __name__ == "__main__":
    main()
