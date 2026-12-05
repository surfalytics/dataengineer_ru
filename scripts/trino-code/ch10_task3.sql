DROP VIEW IF EXISTS memory.ch10.segment_stats;
CREATE VIEW memory.ch10.segment_stats AS
SELECT region, mktsegment, count(*) AS customers
FROM memory.ch10.customers
GROUP BY region, mktsegment
HAVING count(*) >= 50;
SELECT * FROM memory.ch10.segment_stats ORDER BY customers DESC, region, mktsegment LIMIT 5;
SELECT count(*) AS visible_groups FROM memory.ch10.segment_stats;
