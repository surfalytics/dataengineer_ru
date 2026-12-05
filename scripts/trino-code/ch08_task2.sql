SELECT yr, orderpriority, count(*) AS orders, GROUPING(yr, orderpriority) AS g
FROM (SELECT year(orderdate) AS yr, orderpriority FROM tpch.tiny.orders WHERE year(orderdate) >= 1997)
GROUP BY ROLLUP (yr, orderpriority)
ORDER BY g, yr, orderpriority;
