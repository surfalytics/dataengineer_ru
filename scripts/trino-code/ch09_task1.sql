SELECT orderstatus, count(*) AS orders,
       CAST(round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS double) AS share_pct
FROM tpch.tiny.orders
GROUP BY orderstatus
ORDER BY orderstatus;
