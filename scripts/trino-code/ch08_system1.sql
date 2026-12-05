SHOW SCHEMAS FROM system;
SELECT coordinator, state FROM system.runtime.nodes;
SELECT count(*) > 0 AS has_queries FROM system.runtime.queries;
