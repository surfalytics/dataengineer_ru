SHOW TABLES FROM tpch.information_schema;
SELECT table_name, column_name, data_type
FROM tpch.information_schema.columns
WHERE table_schema = 'tiny' AND table_name = 'nation'
ORDER BY ordinal_position;
