-- @setup
CREATE TABLE staging_orders AS SELECT * FROM (VALUES
  (1, 101,  'new',      25.0, DATE '2026-01-09'),
  (2, 102,  'paid',     40.0, DATE '2026-01-05'),
  (3, NULL, 'paid',     15.0, DATE '2026-01-09'),
  (4, 103,  'shipped',  -5.0, DATE '2026-01-09'),
  (5, 104,  'lost',     30.0, DATE '2026-01-10'),
  (6, 105,  'paid',     60.0, DATE '2026-01-10'),
  (6, 106,  'paid',     70.0, DATE '2026-01-10'),
  (8, 107,  'new',      20.0, DATE '2026-01-10')
) t(order_id, customer_id, status, amount, order_date);
-- @audit
CREATE VIEW audit_failures AS
SELECT order_id, 'customer_id пустой' AS reason FROM staging_orders WHERE customer_id IS NULL
UNION ALL
SELECT order_id, 'amount вне 0..10000' FROM staging_orders WHERE amount NOT BETWEEN 0 AND 10000
UNION ALL
SELECT order_id, 'недопустимый status' FROM staging_orders WHERE status NOT IN ('new', 'paid', 'shipped')
UNION ALL
SELECT order_id, 'order_id повторяется' FROM staging_orders GROUP BY order_id HAVING count(*) > 1;

SELECT * FROM audit_failures ORDER BY order_id;
-- @publish
CREATE TABLE prod_orders AS
SELECT * FROM staging_orders WHERE order_id NOT IN (SELECT order_id FROM audit_failures);

CREATE TABLE dead_letter AS
SELECT s.*, string_agg(f.reason, '; ') AS reasons
FROM staging_orders s JOIN audit_failures f USING (order_id)
GROUP BY ALL;

SELECT (SELECT count(*) FROM staging_orders) AS staged,
       (SELECT count(*) FROM prod_orders)    AS published,
       (SELECT count(*) FROM dead_letter)    AS quarantined;
-- @check
SELECT count(*) AS must_be_zero
FROM prod_orders WHERE order_id IN (SELECT order_id FROM dead_letter);
-- @task1
SELECT reason, count(*) AS rows_failed FROM audit_failures GROUP BY reason ORDER BY reason;
-- @task2
SELECT order_id, customer_id, reasons FROM dead_letter ORDER BY order_id, customer_id;
-- @task3
SELECT order_id, order_date FROM prod_orders WHERE order_date < DATE '2026-01-09';
