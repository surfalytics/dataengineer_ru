SELECT cardinality(map_union(h)) AS keys,
       element_at(map_union(h), 'BUILDING') < 337 AS lost_counts
FROM (
  SELECT histogram(mktsegment) AS h
  FROM tpch.tiny.customer
  GROUP BY custkey % 2
);
