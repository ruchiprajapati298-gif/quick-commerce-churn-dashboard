# SAP Analytics Cloud (SAC) Build Guide — Quick-Commerce Churn & Retention

Use `data/processed/sac_churn_planning_model.csv` (and optionally `data/processed/scored_customers.csv`) to build the live Story & Planning workbook inside SAP Analytics Cloud.

## 1. Create the Planning Data Model
1. Open **Modeler → Start with Data → Import from Local File**.
2. Upload `data/processed/sac_churn_planning_model.csv`.
3. Map columns:
   - `plan_year` → **Date** (`Year` granularity)
   - `version` → **Version** (`Actual`, `Budget`, `Forecast`)
   - `city_tier` → **Generic Dimension** (`City_Tier`: Tier 1, Tier 2, Tier 3)
   - `target_segment` → **Generic Dimension** (`Target_Segment`)
   - Measures (`SUM`): `targeted_customers`, `campaign_budget_inr`, `expected_retained_customers`, `expected_revenue_saved_inr`, `net_impact_inr`
4. Create **Calculated Measures**:
   - `ROI_Multiple` = `[expected_revenue_saved_inr] / [campaign_budget_inr]`
   - `Cost_Per_Retained` = `[campaign_budget_inr] / [expected_retained_customers]`
5. Enable **Planning** and save as `QCOMM_RETENTION_PLAN_MODEL`.

## 2. Design the 3-Page Story
- **Page 1 — Executive Retention Overview:** Input controls (`City_Tier`, `Target_Segment`), KPI tiles (Total Budget, Retained Customers, Revenue Saved, ROI), and comparison charts (`Budget` vs. `Revenue Saved`).
- **Page 2 — City Tier & Payment Drill-Down:** Import `data/processed/scored_customers.csv` into an Analytic Model (`QCOMM_CHURN_SCORED`) and add linked bar charts comparing **Churn % by City Tier**, **UPI vs. COD**, and **Acquisition Channel**.
- **Page 3 — Campaign Budget Planning Table:** Input-enabled table (`City_Tier` × `Target_Segment` across `Version`). Allow planners to edit `campaign_budget_inr` using **Top-Down Spreading** and **Cell Locking**.

## 3. Advanced Planning — Data Action (`DA_SIMULATE_RETENTION_UPLIFT`)
Create a **Data Action** with parameter `P_BUDGET_LIFT` (default `0.15`):
```text
MEMBERSET [d/Version] = "public.Forecast"
DATA([d/Measures] = "campaign_budget_inr") =
    RESULTLOOKUP([d/Version] = "public.Budget") * (1 + %P_BUDGET_LIFT%)
DATA([d/Measures] = "expected_revenue_saved_inr") =
    RESULTLOOKUP([d/Version] = "public.Budget") * (1 + %P_BUDGET_LIFT% * 0.85)
```
Attach a trigger button labeled **"Simulate Retention Budget Uplift"** on Story Page 3.
