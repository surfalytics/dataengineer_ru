EXPLAIN SELECT orderstatus, count(*) AS cnt FROM tpch.tiny.orders GROUP BY orderstatus;
