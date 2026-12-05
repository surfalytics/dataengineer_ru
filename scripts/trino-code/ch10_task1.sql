DROP VIEW IF EXISTS memory.ch10.customers_europe;
CREATE VIEW memory.ch10.customers_europe AS
SELECT custkey, name, mktsegment, nation
FROM memory.ch10.customers
WHERE region = 'EUROPE';
SELECT nation, count(*) AS customers
FROM memory.ch10.customers_europe
GROUP BY nation
ORDER BY nation;
