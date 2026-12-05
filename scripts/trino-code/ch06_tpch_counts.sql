SELECT 'tiny' AS schema_name, count(*) AS orders FROM tpch.tiny.orders
UNION ALL
SELECT 'sf1', count(*) FROM tpch.sf1.orders
UNION ALL
SELECT 'sf3', count(*) FROM tpch.sf3.orders
ORDER BY orders;
