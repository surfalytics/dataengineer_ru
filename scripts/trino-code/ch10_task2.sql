DROP VIEW IF EXISTS memory.ch10.customers_masked;
CREATE VIEW memory.ch10.customers_masked AS
SELECT custkey, name,
       concat(substr(phone, 1, 2), '-***') AS phone,
       mktsegment
FROM memory.ch10.customers;
SELECT * FROM memory.ch10.customers_masked ORDER BY custkey LIMIT 3;
