SELECT 'lineitem' AS table_name, count(*) AS row_count FROM tpch.tiny.lineitem
UNION ALL SELECT 'orders', count(*) FROM tpch.tiny.orders
UNION ALL SELECT 'partsupp', count(*) FROM tpch.tiny.partsupp
UNION ALL SELECT 'customer', count(*) FROM tpch.tiny.customer
ORDER BY row_count DESC;
