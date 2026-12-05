SELECT mktsegment,
       round(avg(acctbal), 2) AS avg_balance,
       max(acctbal) AS max_balance,
       min(acctbal) AS min_balance
FROM tpch.tiny.customer
GROUP BY mktsegment
ORDER BY mktsegment;
