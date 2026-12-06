-- Глава 2: мини-цикл данных в DuckDB (те же блоки, что на странице)
CREATE TABLE stg_orders AS
SELECT * FROM (VALUES
    (1, '2026-03-01 10:00:00', 'anna@example.com', '  Laptop ',  1200.0),
    (2, '2026-03-01 10:05:00', 'bob@example.com',  'Mouse',        25.0),
    (2, '2026-03-01 10:05:00', 'bob@example.com',  'Mouse',        25.0),
    (3, '2026-03-02 09:30:00', NULL,               'Monitor',     300.0),
    (4, '2026-03-02 11:45:00', 'dina@example.com', 'mouse',        25.0),
    (5, '2026-03-03 08:10:00', 'anna@example.com', 'Keyboard',    -80.0),
    (6, '2026-03-03 12:00:00', 'bob@example.com',  'Monitor',     300.0)
) t(order_id, ordered_at, email, product, price);

CREATE TABLE orders_clean AS
SELECT DISTINCT
    order_id,
    CAST(ordered_at AS TIMESTAMP) AS ordered_at,
    email,
    lower(trim(product)) AS product,
    price
FROM stg_orders
WHERE email IS NOT NULL AND price > 0;

CREATE VIEW daily_revenue AS
SELECT CAST(ordered_at AS DATE) AS day, count(*) AS orders, sum(price) AS revenue
FROM orders_clean
GROUP BY day;

SELECT * FROM daily_revenue ORDER BY day;

SELECT
    (SELECT count(*) FROM stg_orders)   AS raw_rows,
    (SELECT count(*) FROM orders_clean) AS clean_rows,
    (SELECT count(*) FROM (
        SELECT order_id FROM orders_clean GROUP BY order_id HAVING count(*) > 1
    )) AS duplicate_ids;

SELECT order_id,
       CASE WHEN email IS NULL THEN 'нет email' ELSE 'цена не больше 0' END AS reason
FROM stg_orders
WHERE email IS NULL OR price <= 0
ORDER BY order_id;

SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'orders_clean'
ORDER BY ordinal_position;

CREATE TABLE files AS
SELECT * FROM (VALUES
    ('sales_2026_11.parquet', DATE '2026-11-28'),
    ('sales_2026_06.parquet', DATE '2026-06-15'),
    ('audit_2025_12.log',     DATE '2025-12-20'),
    ('old_export_2019.csv',   DATE '2019-04-01')
) t(file_name, last_access);

SELECT file_name,
       date_diff('day', last_access, DATE '2026-12-01') AS days_idle,
       CASE
           WHEN date_diff('day', last_access, DATE '2026-12-01') >= 2555 THEN 'delete'
           WHEN date_diff('day', last_access, DATE '2026-12-01') >= 180  THEN 'archive'
           WHEN date_diff('day', last_access, DATE '2026-12-01') >= 90   THEN 'cold'
           ELSE 'hot'
       END AS tier
FROM files
ORDER BY days_idle;
