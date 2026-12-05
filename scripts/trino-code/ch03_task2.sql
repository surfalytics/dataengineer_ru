SELECT table_name, count(*) AS columns
FROM tpch.information_schema.columns
WHERE table_schema = 'tiny'
GROUP BY table_name
ORDER BY columns DESC, table_name;
