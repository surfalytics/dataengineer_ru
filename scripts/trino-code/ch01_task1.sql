SELECT r.name AS region, count(*) AS customers
FROM tpch.tiny.customer AS c
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
GROUP BY r.name
ORDER BY customers DESC, region;
