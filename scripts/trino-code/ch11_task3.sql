SELECT o.orderkey
FROM tpch.tiny.orders AS o
LEFT JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
WHERE c.custkey IS NULL;
