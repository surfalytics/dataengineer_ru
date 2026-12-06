CREATE TABLE sales_target (order_id INTEGER, store VARCHAR, amount DECIMAL(10,2), sale_date DATE);
INSERT INTO sales_target VALUES
    (1, 'Berlin', 120.00, DATE '2026-10-31'),
    (2, 'Paris',   80.50, DATE '2026-11-01'),
    (3, 'Berlin',  45.00, DATE '2026-11-02');

CREATE TEMP TABLE sales_stage AS
SELECT * FROM (VALUES
    (2, 'Paris',  95.00, DATE '2026-11-01'),
    (3, 'Berlin', 45.00, DATE '2026-11-02'),
    (4, 'Rome',   60.00, DATE '2026-11-03')
) AS t(order_id, store, amount, sale_date);

MERGE INTO sales_target AS t
USING sales_stage AS s ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET amount = s.amount
WHEN NOT MATCHED THEN INSERT *;

SELECT * FROM sales_target ORDER BY order_id;

SELECT order_id, count(*) AS copies
FROM sales_target
GROUP BY order_id
HAVING count(*) > 1;

COPY (
    SELECT *, year(sale_date) AS year, month(sale_date) AS month
    FROM sales_target
) TO 'ch09_unload' (FORMAT parquet, PARTITION_BY (year, month), OVERWRITE_OR_IGNORE);

SELECT file FROM glob('ch09_unload/**/*.parquet') ORDER BY file;

SELECT month, count(*) AS orders, sum(amount) AS revenue
FROM read_parquet('ch09_unload/**/*.parquet', hive_partitioning = true)
WHERE month = 11
GROUP BY month;

CREATE TABLE daily_sales_mv AS
SELECT sale_date, store, sum(amount) AS revenue
FROM sales_target
GROUP BY sale_date, store;

INSERT INTO sales_target VALUES (5, 'Rome', 30.00, DATE '2026-11-03');
DELETE FROM daily_sales_mv;
INSERT INTO daily_sales_mv
SELECT sale_date, store, sum(amount) FROM sales_target GROUP BY sale_date, store;
SELECT * FROM daily_sales_mv ORDER BY sale_date, store;

SELECT count(DISTINCT v) AS exact, approx_count_distinct(v) AS approx
FROM (SELECT (i * 7919) % 250000 AS v FROM range(1000000) AS r(i));
