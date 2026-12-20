# SQL Cohort, RFM & Retention Query Results

## Q1: Monthly Cohort Retention Table (M0 to M6 Retention %)

| cohort_month | cohort_users | M0 | M1 | M2 | M3 | M4 | M5 | M6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-06 | 237 | 100.00 | 49.40 | 42.60 | 41.80 | 42.20 | 35.40 | 37.60 |
| 2025-07 | 219 | 100.00 | 57.10 | 45.20 | 47.90 | 37.40 | 42.90 | 42.90 |
| 2025-08 | 220 | 100.00 | 53.60 | 45.50 | 40.00 | 33.60 | 39.10 | 34.50 |
| 2025-09 | 228 | 100.00 | 61.00 | 49.60 | 49.10 | 42.50 | 42.10 | 45.60 |
| 2025-10 | 234 | 100.00 | 53.80 | 47.00 | 46.20 | 39.30 | 42.30 | 43.60 |
| 2025-11 | 242 | 100.00 | 52.50 | 44.60 | 41.30 | 37.60 | 33.50 | 40.50 |
| 2025-12 | 245 | 100.00 | 55.10 | 38.80 | 45.70 | 41.60 | 46.10 | 39.60 |
| 2026-01 | 281 | 100.00 | 54.40 | 43.80 | 42.30 | 42.30 | 39.10 | 38.40 |
| 2026-02 | 256 | 100.00 | 57.80 | 45.70 | 41.00 | 39.10 | 35.90 | 34.80 |
| 2026-03 | 263 | 100.00 | 57.80 | 44.90 | 44.10 | 39.50 | 37.60 | 24.70 |
| 2026-04 | 276 | 100.00 | 58.70 | 49.60 | 47.10 | 38.80 | 29.70 | 23.90 |
| 2026-05 | 264 | 100.00 | 60.20 | 47.70 | 40.90 | 32.60 | 25.80 | 15.20 |
| 2026-06 | 300 | 100.00 | 60.30 | 42.30 | 32.00 | 19.30 | 16.00 | — |
| 2026-07 | 285 | 100.00 | 60.40 | 40.70 | 24.60 | 15.10 | — | — |
| 2026-08 | 302 | 100.00 | 56.60 | 36.80 | 15.20 | — | — | — |

## Q2: RFM Customer Segmentation (Window Functions)

| rfm_segment | customers | avg_recency_days | avg_orders | total_spend_inr | avg_ltv_inr |
| --- | --- | --- | --- | --- | --- |
| Champions | 1,395 | 52.30 | 10.50 | 10,654,116.00 | 7,637.00 |
| At-Risk High-Value | 564 | 182.80 | 9.90 | 4,158,083.00 | 7,372.00 |
| Discount Hunters / Churned | 1,413 | 311.40 | 1.50 | 1,151,641.00 | 815.00 |
| Loyal Regulars | 492 | 60.20 | 3.40 | 934,824.00 | 1,900.00 |
| Hibernating Regulars | 136 | 95.20 | 1.80 | 109,560.00 | 806.00 |

## Q3: Churn Rate & Revenue at Risk by Acquisition Channel

| acquisition_channel | customers | churned_customers | churn_rate_pct | avg_delivered_orders | avg_ltv_inr |
| --- | --- | --- | --- | --- | --- |
| First-Order Discount Ad | 1,372 | 1,119 | 81.56 | 4.49 | 2,961.00 |
| Cashback Promo | 846 | 657 | 77.66 | 4.95 | 3,262.00 |
| Influencer Campaign | 421 | 315 | 74.82 | 6.10 | 4,504.00 |
| Referral | 646 | 402 | 62.23 | 8.60 | 6,258.00 |
| Organic Search | 715 | 435 | 60.84 | 8.22 | 5,940.00 |

## Q4: Payment Method Impact (UPI vs COD vs Card vs Wallet)

| payment_method | total_orders | cancelled_orders | cancel_rate_pct | avg_rating | net_gmv_inr |
| --- | --- | --- | --- | --- | --- |
| COD | 6,164 | 1,241 | 20.13 | 3.53 | 4,360,959.00 |
| Digital Wallet | 2,700 | 294 | 10.89 | 3.79 | 1,860,293.00 |
| UPI | 15,252 | 1,588 | 10.41 | 3.83 | 10,806,146.00 |
| Credit/Debit Card | 4,533 | 431 | 9.51 | 3.86 | 3,231,709.00 |

## Q5: City Tier Retention, Payment Mix & SLA Performance

| city_tier | customers | churn_rate_pct | avg_delay_rate_pct | cod_share_pct | upi_share_pct | total_revenue_inr |
| --- | --- | --- | --- | --- | --- | --- |
| Tier 1 | 2,253 | 71.24 | 18.19 | 17.70 | 54.80 | 10,262,356.00 |
| Tier 2 | 1,145 | 75.02 | 26.11 | 31.70 | 44.00 | 4,586,754.00 |
| Tier 3 | 602 | 77.08 | 36.06 | 45.70 | 34.90 | 2,159,113.00 |

## Q6: Category Cancellation, Delay & Profitability Breakdown

| category | total_orders | cancel_rate_pct | return_rate_pct | delay_rate_pct | avg_rating | total_profit_inr |
| --- | --- | --- | --- | --- | --- | --- |
| Quick Electronics | 2,058 | 20.70 | 4.37 | 28.28 | 3.39 | 669,333.00 |
| Fresh Produce | 5,348 | 14.81 | 4.53 | 19.97 | 3.65 | 293,344.00 |
| Baby & Wellness | 3,529 | 12.47 | 2.04 | 19.33 | 3.78 | 1,060,547.00 |
| Personal Care | 3,381 | 11.62 | 2.04 | 18.72 | 3.81 | 900,775.00 |
| Dairy & Bakery | 5,573 | 10.91 | 1.99 | 18.57 | 3.83 | 300,969.00 |
| Snacks & Beverages | 4,764 | 10.87 | 1.57 | 18.95 | 3.86 | 624,663.00 |
| Household Essentials | 3,996 | 9.43 | 2.08 | 18.82 | 3.87 | 499,590.00 |

## Q7: Delivery Delay Impact on Cancellation & Customer Rating

| delivery_sla_status | orders | cancel_rate_pct | avg_rating | complaint_rate_pct |
| --- | --- | --- | --- | --- |
| Delayed (>5m past SLA) | 5,655 | 28.63 | 2.41 | 34.31 |
| On-Time Delivery | 22,994 | 8.42 | 4.10 | 8.68 |

## Q8: Plus Membership Effect on Retention & LTV

| membership_tier | customers | churn_rate_pct | avg_orders | avg_ltv_inr |
| --- | --- | --- | --- | --- |
| Non-Member | 3,225 | 77.18 | 5.03 | 3,475.00 |
| Plus Member | 775 | 56.65 | 10.51 | 7,487.00 |
