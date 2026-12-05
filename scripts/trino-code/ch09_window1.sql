SELECT custkey, mktsegment, acctbal,
       round(avg(acctbal) OVER (), 2) AS avg_all,
       round(avg(acctbal) OVER (PARTITION BY mktsegment), 2) AS avg_segment
FROM tpch.tiny.customer
ORDER BY custkey
LIMIT 4;
