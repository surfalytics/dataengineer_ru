SELECT 'tiny' AS scale, count(*) AS customers FROM tpch.tiny.customer
UNION ALL
SELECT 'sf1', count(*) FROM tpch.sf1.customer;
