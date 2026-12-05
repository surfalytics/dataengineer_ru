SELECT mktsegment, round(sum(acctbal), 1) AS acctbal_per_mktsegment
FROM tpch.tiny.customer
GROUP BY mktsegment
ORDER BY mktsegment;
SELECT mktsegment, round(sum(acctbal), 1) AS acctbal_per_mktsegment
FROM tpch.tiny.customer
GROUP BY mktsegment
HAVING sum(acctbal) > 1300000
ORDER BY mktsegment;
