CREATE SCHEMA IF NOT EXISTS memory.ch10;
DROP TABLE IF EXISTS memory.ch10.customers;
CREATE TABLE memory.ch10.customers AS
SELECT c.custkey, c.name, c.phone, c.acctbal, c.mktsegment,
       n.name AS nation, r.name AS region
FROM tpch.tiny.customer AS c
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey;
SELECT count(*) AS customers, count(DISTINCT region) AS regions FROM memory.ch10.customers;
