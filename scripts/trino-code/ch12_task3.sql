SELECT orderkey, count(*) AS lines
FROM tpch.sf1.lineitem
GROUP BY orderkey
ORDER BY lines DESC, orderkey
LIMIT 3;
