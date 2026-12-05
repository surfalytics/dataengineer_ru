DROP TABLE IF EXISTS memory.ch01.orders_by_year;
CREATE TABLE memory.ch01.orders_by_year AS
SELECT year(orderdate) AS order_year,
       count(*) AS orders_count,
       round(avg(totalprice)) AS avg_price
FROM tpch.tiny.orders
GROUP BY year(orderdate);

SELECT * FROM memory.ch01.orders_by_year ORDER BY order_year;
