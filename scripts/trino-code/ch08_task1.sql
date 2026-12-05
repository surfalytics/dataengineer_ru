SELECT n.name AS nation, count(*) AS big_orders
FROM tpch.tiny.orders AS o
JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
WHERE o.totalprice > 300000
GROUP BY n.name
HAVING count(*) >= 5
ORDER BY big_orders DESC, nation
LIMIT 5;
