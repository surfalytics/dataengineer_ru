USE tpch.tiny;

-- коррелированный подзапрос и его замена на LEFT JOIN: разница должна быть пустой
SELECT count(*) AS different_rows
FROM (
    SELECT
        (SELECT name FROM region r WHERE regionkey = n.regionkey) AS region_name,
        n.name AS nation_name
    FROM nation n
    EXCEPT
    SELECT r.name AS region_name, n.name AS nation_name
    FROM nation n LEFT OUTER JOIN region r ON r.regionkey = n.regionkey
);

-- пример 4-7: IN с подзапросом (semi-join)
SELECT count(DISTINCT o.orderkey) AS orders_same_country
FROM lineitem l
  JOIN orders o ON o.orderkey = l.orderkey
  JOIN customer c ON o.custkey = c.custkey
WHERE c.nationkey IN (
    SELECT s.nationkey
    FROM part p
      JOIN partsupp ps ON p.partkey = ps.partkey
      JOIN supplier s ON ps.suppkey = s.suppkey
    WHERE p.partkey = l.partkey
);
