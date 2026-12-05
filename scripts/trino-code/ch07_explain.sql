EXPLAIN
SELECT orderkey, totalprice
FROM tpch.tiny.orders
WHERE orderstatus = 'F' AND totalprice > 400000;
