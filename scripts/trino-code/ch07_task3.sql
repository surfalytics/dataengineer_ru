CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.customers_copy;
CREATE TABLE memory.ch07.customers_copy AS
SELECT custkey, name, nationkey FROM tpch.tiny.customer WHERE custkey <= 1000;

INSERT INTO memory.ch07.customers_copy
SELECT custkey, name, nationkey FROM tpch.tiny.customer
WHERE custkey > (SELECT max(custkey) FROM memory.ch07.customers_copy);

INSERT INTO memory.ch07.customers_copy
SELECT custkey, name, nationkey FROM tpch.tiny.customer
WHERE custkey > (SELECT max(custkey) FROM memory.ch07.customers_copy);

SELECT count(*) AS total, count(DISTINCT custkey) AS uniq FROM memory.ch07.customers_copy;
