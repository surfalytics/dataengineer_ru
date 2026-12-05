EXPLAIN
SELECT orderkey
FROM tpch.tiny.orders
WHERE orderstatus = 'O' AND orderpriority = '1-URGENT';
