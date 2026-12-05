CREATE SCHEMA IF NOT EXISTS memory.ch01;
DROP TABLE IF EXISTS memory.ch01.region_manager;
CREATE TABLE memory.ch01.region_manager AS
SELECT * FROM (VALUES
  ('AFRICA', 'Anna'), ('AMERICA', 'Boris'), ('ASIA', 'Clara'),
  ('EUROPE', 'Dmitry'), ('MIDDLE EAST', 'Elena')
) AS t (region, manager);

SELECT m.manager, r.name AS region,
       count(*) AS orders_count,
       CAST(round(sum(o.totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders AS o
JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
JOIN memory.ch01.region_manager AS m ON r.name = m.region
GROUP BY m.manager, r.name
ORDER BY total_price DESC;
