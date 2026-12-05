SELECT source, row_count
FROM (
  SELECT 'tpch.tiny.customer' AS source, count(*) AS row_count FROM tpch.tiny.customer
  UNION ALL
  SELECT 'tpcds.tiny.customer', count(*) FROM tpcds.tiny.customer
  UNION ALL
  SELECT 'memory.ch06.orders_copy', count(*) FROM memory.ch06.orders_copy
)
ORDER BY source;
