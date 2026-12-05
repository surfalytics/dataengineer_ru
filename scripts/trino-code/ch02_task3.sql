CREATE SCHEMA IF NOT EXISTS memory.ch02;
DROP TABLE IF EXISTS memory.ch02.europe_nations;
CREATE TABLE memory.ch02.europe_nations AS
SELECT n.name AS nation
FROM tpch.tiny.nation AS n
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
WHERE r.name = 'EUROPE';
SELECT nation FROM memory.ch02.europe_nations ORDER BY nation;
