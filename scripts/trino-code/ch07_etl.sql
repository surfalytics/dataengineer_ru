CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.orders_copy;

-- Extract + Load: первая порция (CTAS)
CREATE TABLE memory.ch07.orders_copy AS
SELECT orderkey, orderdate, orderstatus, totalprice
FROM tpch.tiny.orders
WHERE orderdate < DATE '1995-01-01';

-- Следующая порция (INSERT SELECT)
INSERT INTO memory.ch07.orders_copy
SELECT orderkey, orderdate, orderstatus, totalprice
FROM tpch.tiny.orders
WHERE orderdate >= DATE '1995-01-01' AND orderdate < DATE '1996-01-01';

SELECT count(*) AS rows_loaded, min(orderdate) AS first_day, max(orderdate) AS last_day
FROM memory.ch07.orders_copy;
