CREATE SCHEMA IF NOT EXISTS memory.ch12;
DROP TABLE IF EXISTS memory.ch12.orders_copy;
DROP TABLE IF EXISTS memory.ch12.customer_copy;
CREATE TABLE memory.ch12.orders_copy AS SELECT * FROM tpch.tiny.orders;
CREATE TABLE memory.ch12.customer_copy AS SELECT * FROM tpch.tiny.customer;
SHOW STATS FOR memory.ch12.orders_copy;
