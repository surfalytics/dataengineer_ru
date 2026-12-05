SELECT orderpriority,
       count(DISTINCT custkey) AS exact_customers,
       approx_distinct(custkey) AS approx_customers,
       CAST(round(100.0 * abs(approx_distinct(custkey) - count(DISTINCT custkey)) / count(DISTINCT custkey), 2) AS double) AS error_pct
FROM tpch.tiny.orders
GROUP BY orderpriority
ORDER BY orderpriority;
