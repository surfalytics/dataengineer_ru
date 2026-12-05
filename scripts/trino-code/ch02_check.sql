SELECT version() AS trino_version;
SELECT coordinator, state FROM system.runtime.nodes;
SELECT count(*) FROM tpch.sf1.nation;
SHOW SCHEMAS FROM tpch;
