SELECT count(*) AS only_in_source
FROM (
  SELECT orderkey, totalprice FROM tpch.tiny.orders
  EXCEPT
  SELECT orderkey, totalprice FROM memory.ch06.orders_copy
);
