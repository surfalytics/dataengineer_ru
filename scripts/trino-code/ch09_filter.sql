SELECT orderpriority, count(*) AS orders, round(avg(totalprice), 2) AS avg_price
FROM tpch.tiny.orders
WHERE orderstatus = 'F'
  AND orderdate BETWEEN DATE '1994-01-01' AND DATE '1994-12-31'
GROUP BY orderpriority
ORDER BY orderpriority;
