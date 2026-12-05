CREATE SCHEMA IF NOT EXISTS memory.ch03;
DROP TABLE IF EXISTS memory.ch03.nation_region;
CREATE TABLE memory.ch03.nation_region AS
SELECT n.nationkey, n.name AS nation, r.name AS region
FROM tpch.tiny.nation AS n
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey;
SELECT region, count(*) AS nations FROM memory.ch03.nation_region GROUP BY region ORDER BY region;
