SELECT count(*) AS tables_in_tiny
FROM tpch.information_schema.tables
WHERE table_schema = 'tiny';
