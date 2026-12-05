SELECT coordinator, state, count(*) AS nodes
FROM system.runtime.nodes
GROUP BY coordinator, state;
