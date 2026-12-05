SELECT regionkey, array_agg(name ORDER BY name DESC) AS nations
FROM tpch.tiny.nation
WHERE regionkey < 2
GROUP BY regionkey
ORDER BY regionkey;
