SHOW CATALOGS;
SELECT catalog_name, connector_name
FROM system.metadata.catalogs
ORDER BY catalog_name;
