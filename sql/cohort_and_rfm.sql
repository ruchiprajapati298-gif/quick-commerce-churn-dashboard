-- Analytical SQL Pack: Monthly Cohorts, RFM Segmentation, Payment & SLA Drivers

-- Q1: Monthly Cohort Retention Table (M0 to M6 Retention %)
WITH cohort_size AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_users
    FROM vw_orders_enriched
    WHERE cohort_index_month = 0
    GROUP BY cohort_month
),
active_by_month AS (
    SELECT cohort_month, cohort_index_month, COUNT(DISTINCT customer_id) AS active_users
    FROM vw_orders_enriched
    WHERE cohort_index_month BETWEEN 0 AND 6
    GROUP BY cohort_month, cohort_index_month
)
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
FROM active_by_month a
JOIN cohort_size s ON a.cohort_month = s.cohort_month
GROUP BY a.cohort_month, s.cohort_users
ORDER BY a.cohort_month;

-- Q2: RFM Customer Segmentation (Window Functions)
WITH scored AS (
    SELECT
        customer_id,
        recency_days,
        delivered_orders AS frequency,
        COALESCE(lifetime_spend_inr, 0) AS monetary,
        5 - NTILE(4) OVER (ORDER BY recency_days ASC) AS r_score,
        NTILE(4) OVER (ORDER BY delivered_orders ASC) AS f_score,
        NTILE(4) OVER (ORDER BY COALESCE(lifetime_spend_inr, 0) ASC) AS m_score
    FROM vw_customer_360
),
labeled AS (
    SELECT *,
        CASE
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 2 THEN 'Loyal Regulars'
            WHEN r_score <= 2 AND m_score >= 3 THEN 'At-Risk High-Value'
            WHEN r_score <= 2 AND f_score <= 2 AND m_score <= 2 THEN 'Discount Hunters / Churned'
            ELSE 'Hibernating Regulars'
        END AS rfm_segment
    FROM scored
)
SELECT
    rfm_segment,
    COUNT(*) AS customers,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 1) AS avg_orders,
    ROUND(SUM(monetary), 0) AS total_spend_inr,
    ROUND(AVG(monetary), 0) AS avg_ltv_inr
FROM labeled
GROUP BY rfm_segment
ORDER BY total_spend_inr DESC;

-- Q3: Churn Rate & Revenue at Risk by Acquisition Channel
SELECT
    acquisition_channel,
    COUNT(*) AS customers,
    SUM(is_churned) AS churned_customers,
    ROUND(AVG(is_churned) * 100.0, 2) AS churn_rate_pct,
    ROUND(AVG(delivered_orders), 2) AS avg_delivered_orders,
    ROUND(AVG(lifetime_spend_inr), 0) AS avg_ltv_inr
FROM vw_customer_360
GROUP BY acquisition_channel
ORDER BY churn_rate_pct DESC;

-- Q4: Payment Method Impact (UPI vs COD vs Card vs Wallet)
SELECT
    payment_method,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating,
    ROUND(SUM(net_order_value_inr), 0) AS net_gmv_inr
FROM fact_orders
GROUP BY payment_method
ORDER BY cancel_rate_pct DESC;

-- Q5: City Tier Retention, Payment Mix & SLA Performance
SELECT
    city_tier,
    COUNT(*) AS customers,
    ROUND(AVG(is_churned) * 100.0, 2) AS churn_rate_pct,
    ROUND(AVG(delay_rate_pct), 2) AS avg_delay_rate_pct,
    ROUND(SUM(CASE WHEN preferred_payment = 'COD' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS cod_share_pct,
    ROUND(SUM(CASE WHEN preferred_payment = 'UPI' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS upi_share_pct,
    ROUND(SUM(lifetime_spend_inr), 0) AS total_revenue_inr
FROM vw_customer_360
GROUP BY city_tier
ORDER BY city_tier;

-- Q6: Category Cancellation, Delay & Profitability Breakdown
SELECT
    category,
    COUNT(*) AS total_orders,
    ROUND(SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(SUM(CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS return_rate_pct,
    ROUND(AVG(is_delayed) * 100.0, 2) AS delay_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating,
    ROUND(SUM(net_profit_inr), 0) AS total_profit_inr
FROM vw_orders_enriched
GROUP BY category
ORDER BY cancel_rate_pct DESC;

-- Q7: Delivery Delay Impact on Cancellation & Customer Rating
SELECT
    CASE WHEN is_delayed = 1 THEN 'Delayed (>5m past SLA)' ELSE 'On-Time Delivery' END AS delivery_sla_status,
    COUNT(*) AS orders,
    ROUND(SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(AVG(customer_rating), 2) AS avg_rating,
    ROUND(SUM(support_complaint) * 100.0 / COUNT(*), 2) AS complaint_rate_pct
FROM fact_orders
GROUP BY delivery_sla_status;

-- Q8: Plus Membership Effect on Retention & LTV
SELECT
    CASE WHEN is_plus_member = 1 THEN 'Plus Member' ELSE 'Non-Member' END AS membership_tier,
    COUNT(*) AS customers,
    ROUND(AVG(is_churned) * 100.0, 2) AS churn_rate_pct,
    ROUND(AVG(delivered_orders), 2) AS avg_orders,
    ROUND(AVG(lifetime_spend_inr), 0) AS avg_ltv_inr
FROM vw_customer_360
GROUP BY membership_tier;
