CREATE SCHEMA IF NOT EXISTS memory.ch11;
DROP TABLE IF EXISTS memory.ch11.orders_summary;
CREATE TABLE memory.ch11.orders_summary AS
SELECT orderpriority,
       count(*) AS orders_count,
       CAST(round(sum(totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders
GROUP BY orderpriority;
