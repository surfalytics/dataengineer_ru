SELECT mktsegment, custkey, acctbal, rnk
FROM (
  SELECT mktsegment, custkey, acctbal,
         rank() OVER (PARTITION BY mktsegment ORDER BY acctbal DESC) AS rnk
  FROM tpch.tiny.customer
)
WHERE rnk <= 2
ORDER BY mktsegment, rnk;
