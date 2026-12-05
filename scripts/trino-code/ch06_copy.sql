CREATE SCHEMA IF NOT EXISTS memory.ch06;
DROP TABLE IF EXISTS memory.ch06.orders_copy;
CREATE TABLE memory.ch06.orders_copy AS
SELECT orderkey, custkey, orderstatus, totalprice, orderdate
FROM tpch.tiny.orders;
SELECT count(*) AS rows_in_copy, sum(totalprice) AS total FROM memory.ch06.orders_copy;
