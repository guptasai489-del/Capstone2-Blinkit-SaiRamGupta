-- E3 (X1): SLA compliance by distance_km buckets, overall and excluding Whitefield
SELECT
    CASE
        WHEN distance_km < 1.0 THEN '1. Under 1.0 km'
        WHEN distance_km <= 1.5 THEN '2. 1.0 to 1.5 km'
        ELSE '3. Over 1.5 km'
    END AS distance_bucket,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY distance_bucket
ORDER BY distance_bucket;

-- Same buckets excluding the weakest cluster (Whitefield)
SELECT
    CASE
        WHEN distance_km < 1.0 THEN '1. Under 1.0 km'
        WHEN distance_km <= 1.5 THEN '2. 1.0 to 1.5 km'
        ELSE '3. Over 1.5 km'
    END AS distance_bucket,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered' AND cluster <> 'Whitefield'
GROUP BY distance_bucket
ORDER BY distance_bucket;