EXPLAIN
SELECT orderpriority, count(*) AS orders
FROM tpch.tiny.orders
WHERE orderstatus = 'F'
GROUP BY orderpriority;
