SELECT c.name, round(sum(o.totalprice), 2) AS total
FROM memory.ch06.orders_copy AS o
JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
GROUP BY c.name
ORDER BY total DESC, c.name
LIMIT 3;
