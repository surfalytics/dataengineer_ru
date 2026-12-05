SELECT 1, 1+1, upper('lower');
SELECT custkey, nationkey, acctbal, round(acctbal) AS rounded
FROM tpch.tiny.customer
ORDER BY custkey
LIMIT 3;
SELECT custkey, acctbal FROM tpch.tiny.customer
WHERE acctbal > 0 AND acctbal < 20
ORDER BY custkey;
