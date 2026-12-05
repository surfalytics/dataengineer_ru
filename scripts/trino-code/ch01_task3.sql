DROP TABLE IF EXISTS memory.ch01.top_customers;
CREATE TABLE memory.ch01.top_customers AS
SELECT custkey, CAST(round(sum(totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders
GROUP BY custkey
ORDER BY total_price DESC, custkey
LIMIT 5;

SELECT c.name, t.total_price
FROM memory.ch01.top_customers AS t
JOIN tpch.tiny.customer AS c ON t.custkey = c.custkey
ORDER BY t.total_price DESC, c.name;
