SELECT cardinality(merge(daily)) AS merged_approx, count(*) AS parts
FROM (
  SELECT approx_set(custkey) AS daily
  FROM tpch.tiny.orders
  GROUP BY year(orderdate)
);
