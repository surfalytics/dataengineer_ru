SELECT count(*) AS customers_without_orders
FROM tpch.tiny.customer AS c
WHERE NOT EXISTS (SELECT 1 FROM tpch.tiny.orders AS o WHERE o.custkey = c.custkey);
SELECT count(*) AS customers_without_orders
FROM tpch.tiny.customer
WHERE custkey NOT IN (SELECT custkey FROM tpch.tiny.orders);
SELECT count(*) AS customers_without_orders
FROM tpch.tiny.customer AS c
LEFT JOIN tpch.tiny.orders AS o ON o.custkey = c.custkey
WHERE o.orderkey IS NULL;
