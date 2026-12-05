SELECT regionkey, name
FROM tpch.tiny.nation
WHERE regionkey = (SELECT regionkey FROM tpch.tiny.region WHERE name = 'AMERICA')
ORDER BY name;
SELECT count(*) AS n FROM tpch.tiny.nation
WHERE regionkey IN (SELECT regionkey FROM tpch.tiny.region WHERE name LIKE 'A%');
SELECT r.name,
  EXISTS (SELECT 1 FROM tpch.tiny.nation AS n WHERE n.regionkey = r.regionkey AND n.name = 'CHINA') AS has_china
FROM tpch.tiny.region AS r
ORDER BY r.name;
SELECT 1 NOT IN (SELECT x FROM (VALUES 2, CAST(NULL AS integer)) AS t(x)) AS not_in_null;
SELECT 1 <> ALL (SELECT x FROM (VALUES 2, 3) AS t(x)) AS not_in_values;
SELECT 1 = ALL (SELECT x FROM (VALUES 1) AS t(x) WHERE x > 5) AS all_on_empty;
