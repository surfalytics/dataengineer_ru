CREATE SCHEMA IF NOT EXISTS memory.ch08;
DROP VIEW IF EXISTS memory.ch08.rich_customers;
CREATE VIEW memory.ch08.rich_customers AS
SELECT c.custkey, c.name, n.name AS nation, c.acctbal
FROM tpch.tiny.customer AS c
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
WHERE c.acctbal > 9900;
SELECT * FROM memory.ch08.rich_customers ORDER BY custkey LIMIT 3;
SHOW CREATE VIEW memory.ch08.rich_customers;
