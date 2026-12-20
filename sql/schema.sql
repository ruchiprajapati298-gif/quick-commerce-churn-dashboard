-- Star Schema DDL: Indian Quick-Commerce Customer Churn & Retention Warehouse
PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS vw_orders_enriched;
DROP VIEW IF EXISTS vw_customer_360;
DROP TABLE IF EXISTS fact_campaigns;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;

CREATE TABLE dim_customer (
    customer_id          TEXT PRIMARY KEY,
    signup_date          TEXT NOT NULL,
    cohort_month         TEXT NOT NULL,
    city                 TEXT NOT NULL,
    city_tier            TEXT NOT NULL,
    state                TEXT NOT NULL,
    acquisition_channel  TEXT NOT NULL,
    preferred_payment    TEXT NOT NULL,
    age_group            TEXT NOT NULL,
    is_plus_member       INTEGER NOT NULL
);

CREATE TABLE dim_product (
    product_id        TEXT PRIMARY KEY,
    product_name      TEXT NOT NULL,
    category          TEXT NOT NULL,
    avg_price_inr     REAL NOT NULL,
    margin_pct        REAL NOT NULL,
    repeat_affinity   REAL NOT NULL,
    base_cancel_risk  REAL NOT NULL
);

CREATE TABLE fact_orders (
    order_id               TEXT PRIMARY KEY,
    order_date             TEXT NOT NULL,
    order_month            TEXT NOT NULL,
    customer_id            TEXT NOT NULL,
    product_id             TEXT NOT NULL,
    quantity               INTEGER NOT NULL,
    payment_method         TEXT NOT NULL,
    gross_order_value_inr  REAL NOT NULL,
    discount_pct           REAL NOT NULL,
    discount_amount_inr    REAL NOT NULL,
    net_order_value_inr    REAL NOT NULL,
    cogs_inr               REAL NOT NULL,
    net_profit_inr         REAL NOT NULL,
    promised_sla_mins      INTEGER NOT NULL,
    actual_delivery_mins   INTEGER NOT NULL,
    is_delayed             INTEGER NOT NULL,
    order_status           TEXT NOT NULL,
    customer_rating        INTEGER NOT NULL,
    support_complaint      INTEGER NOT NULL,
    is_first_order         INTEGER NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id)
);

CREATE TABLE fact_campaigns (
    plan_year                    INTEGER NOT NULL,
    version                      TEXT NOT NULL,
    city_tier                    TEXT NOT NULL,
    target_segment               TEXT NOT NULL,
    targeted_customers           INTEGER NOT NULL,
    incentive_per_user_inr       REAL NOT NULL,
    campaign_budget_inr          REAL NOT NULL,
    expected_save_rate           REAL NOT NULL,
    expected_retained_customers  INTEGER NOT NULL,
    expected_revenue_saved_inr   REAL NOT NULL
);

CREATE INDEX idx_orders_cust   ON fact_orders(customer_id);
CREATE INDEX idx_orders_month  ON fact_orders(order_month);
CREATE INDEX idx_orders_status ON fact_orders(order_status);
CREATE INDEX idx_orders_pay    ON fact_orders(payment_method);

-- Enriched Order View
CREATE VIEW vw_orders_enriched AS
SELECT
    o.*,
    c.signup_date,
    c.cohort_month,
    c.city,
    c.city_tier,
    c.state,
    c.acquisition_channel,
    c.preferred_payment,
    c.age_group,
    c.is_plus_member,
    p.product_name,
    p.category,
    p.margin_pct,
    (CAST(substr(o.order_month, 1, 4) AS INTEGER) - CAST(substr(c.cohort_month, 1, 4) AS INTEGER)) * 12
    + (CAST(substr(o.order_month, 6, 2) AS INTEGER) - CAST(substr(c.cohort_month, 6, 2) AS INTEGER))
    AS cohort_index_month
FROM fact_orders o
JOIN dim_customer c ON o.customer_id = c.customer_id
JOIN dim_product p  ON o.product_id = p.product_id;

-- Customer 360 Summary (Churn Label = inactive >= 60 days as of 2026-12-01)
CREATE VIEW vw_customer_360 AS
SELECT
    c.customer_id,
    c.signup_date,
    c.cohort_month,
    c.city,
    c.city_tier,
    c.acquisition_channel,
    c.preferred_payment,
    c.age_group,
    c.is_plus_member,
    COUNT(o.order_id) AS total_orders,
    SUM(CASE WHEN o.order_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    SUM(CASE WHEN o.order_status = 'Returned'  THEN 1 ELSE 0 END) AS returned_orders,
    ROUND(AVG(o.is_delayed) * 100.0, 2) AS delay_rate_pct,
    ROUND(AVG(o.discount_pct) * 100.0, 2) AS avg_discount_pct,
    ROUND(AVG(o.customer_rating), 2) AS avg_rating,
    SUM(o.support_complaint) AS total_complaints,
    ROUND(SUM(CASE WHEN o.order_status = 'Delivered' THEN o.net_order_value_inr ELSE 0 END), 2) AS lifetime_spend_inr,
    ROUND(AVG(CASE WHEN o.order_status = 'Delivered' THEN o.net_order_value_inr ELSE NULL END), 2) AS aov_inr,
    MAX(o.order_date) AS last_order_date,
    CAST(julianday('2026-12-01') - julianday(MAX(o.order_date)) AS INTEGER) AS recency_days,
    CASE WHEN julianday('2026-12-01') - julianday(MAX(o.order_date)) >= 60 THEN 1 ELSE 0 END AS is_churned
FROM dim_customer c
LEFT JOIN fact_orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id;
