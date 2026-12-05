SELECT c.custkey, c.mktsegment, n.name AS nation
FROM tpch.tiny.nation AS n
JOIN tpch.tiny.customer AS c ON n.nationkey = c.nationkey
ORDER BY c.custkey
LIMIT 3;
SELECT c.custkey, c.mktsegment, n.name AS nation
FROM tpch.tiny.nation AS n, tpch.tiny.customer AS c
WHERE n.nationkey = c.nationkey
ORDER BY c.custkey
LIMIT 3;
