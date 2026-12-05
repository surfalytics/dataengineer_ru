SELECT company,
       data_pb,
       nodes,
       round(CAST(data_pb AS double) * 1000 / nodes, 1) AS tb_per_node
FROM memory.ch13.deployments
WHERE data_pb IS NOT NULL AND nodes IS NOT NULL
ORDER BY tb_per_node DESC;
