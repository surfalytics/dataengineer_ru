SELECT orderpriority, count(*) AS orders_count, CAST(round(sum(totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders
GROUP BY orderpriority
ORDER BY orderpriority;
