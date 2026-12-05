-- статистика, которую tpch connector отдаёт в Trino
SHOW STATS FOR (SELECT partkey, orderkey FROM tpch.tiny.lineitem);

-- та же таблица с фильтром: оптимизатор оценивает строки по формуле
SHOW STATS FOR (SELECT partkey, orderkey FROM tpch.tiny.lineitem WHERE partkey = 638);

-- memory connector знает только число строк
CREATE SCHEMA IF NOT EXISTS memory.ch04;
DROP TABLE IF EXISTS memory.ch04.orders_copy;
CREATE TABLE memory.ch04.orders_copy AS SELECT * FROM tpch.tiny.orders;
SHOW STATS FOR (SELECT custkey, totalprice FROM memory.ch04.orders_copy);

-- реальное число строк для partkey = 638
SELECT count(*) AS real_rows FROM tpch.tiny.lineitem WHERE partkey = 638;
