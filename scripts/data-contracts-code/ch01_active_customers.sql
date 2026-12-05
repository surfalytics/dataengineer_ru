-- @setup
CREATE TABLE customers AS SELECT i AS customer_id FROM range(1, 7) t(i);
-- Все открытия приложения: id клиента и сколько секунд длилось открытие
CREATE TABLE opens AS
SELECT * FROM (VALUES
  (1, 30), (1, 45), (1, 12), (1, 60),
  (2, 11), (2, 20), (2, 15),
  (3, 5), (3, 8), (3, 40),
  (4, 3), (4, 4), (4, 6), (4, 2),
  (5, 15), (5, 2),
  (6, 9), (6, 9), (6, 9)
) t(customer_id, duration_seconds);
-- До изменения: каждое открытие записывается как visit
CREATE VIEW visits_v1 AS SELECT * FROM opens;
-- После изменения: visit — это открытие от 10 секунд, остальное стало impression
CREATE VIEW visits_v2 AS SELECT * FROM opens WHERE duration_seconds >= 10;
CREATE VIEW impressions_v2 AS SELECT * FROM opens WHERE duration_seconds < 10;
-- @before
SELECT count(*) AS active_customers
FROM customers c
LEFT JOIN (SELECT customer_id, count(*) AS n FROM visits_v1 GROUP BY customer_id) v USING (customer_id)
WHERE coalesce(v.n, 0) >= 3;
-- @silent
SELECT count(*) AS active_customers
FROM customers c
LEFT JOIN (SELECT customer_id, count(*) AS n FROM visits_v2 GROUP BY customer_id) v USING (customer_id)
WHERE coalesce(v.n, 0) >= 3;
-- @patched
SELECT count(*) AS active_customers
FROM customers c
LEFT JOIN (
  SELECT customer_id, count(*) AS n
  FROM (SELECT customer_id FROM visits_v2 UNION ALL SELECT customer_id FROM impressions_v2)
  GROUP BY customer_id
) v USING (customer_id)
WHERE coalesce(v.n, 0) >= 3;
-- @task1
SELECT c.customer_id
FROM customers c
WHERE (SELECT count(*) FROM visits_v1 v WHERE v.customer_id = c.customer_id) >= 3
  AND (SELECT count(*) FROM visits_v2 v WHERE v.customer_id = c.customer_id) < 3
ORDER BY c.customer_id;
-- @task2
SELECT 'visits_v1' AS table_name, count(*) AS violations FROM visits_v1 WHERE duration_seconds < 10
UNION ALL
SELECT 'visits_v2', count(*) FROM visits_v2 WHERE duration_seconds < 10
ORDER BY table_name;
