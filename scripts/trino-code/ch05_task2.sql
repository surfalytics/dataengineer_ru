SELECT count(*) AS lineitem_rows FROM tpch.tiny.lineitem;

SELECT DISTINCT state
FROM system.runtime.queries
WHERE query = 'SELECT count(*) AS lineitem_rows FROM tpch.tiny.lineitem';
