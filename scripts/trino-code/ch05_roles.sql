SELECT count_if(coordinator) AS coordinators,
       count_if(NOT coordinator) AS workers,
       count(*) AS total_nodes
FROM system.runtime.nodes;
