CREATE SCHEMA IF NOT EXISTS memory.ch10;
DROP VIEW IF EXISTS memory.ch10.customer_safe;
-- В представление попали только безопасные столбцы. Телефон, адрес и баланс скрыты.
CREATE VIEW memory.ch10.customer_safe AS
SELECT custkey, name, nationkey, mktsegment
FROM tpch.tiny.customer;
SELECT * FROM memory.ch10.customer_safe ORDER BY custkey LIMIT 3;
SHOW COLUMNS FROM memory.ch10.customer_safe;
