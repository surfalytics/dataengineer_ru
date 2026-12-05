SELECT year(orderdate) AS year, count(*) AS orders,
       width_bucket(year(orderdate), 1992, 1998, 3) AS bucket
FROM tpch.tiny.orders
GROUP BY year(orderdate)
ORDER BY year;
