-- B2: Dark-store clusters ranked within each city from worst to best late rate using CTE and DENSE_RANK()
WITH cluster_stats AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
        ROUND(100.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
)
SELECT
    city,
    cluster,
    delivered_orders,
    late_orders,
    compliance_pct,
    DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate_pct DESC) AS rank_worst_to_best
FROM cluster_stats
ORDER BY city, rank_worst_to_best;