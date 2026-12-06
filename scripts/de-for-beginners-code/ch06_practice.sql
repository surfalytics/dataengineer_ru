-- Глава 6: OLTP-таблицы, ETL в star schema, SCD. Один сеанс DuckDB, блоки идут по порядку.

-- Шаг 1. OLTP-база пекарни
CREATE TABLE products (product_id INT PRIMARY KEY, product_name VARCHAR, category VARCHAR, price DECIMAL(6,2));
INSERT INTO products VALUES
    (101, 'Cupcakes',   'Pastries', 25.00),
    (102, 'Donuts',     'Pastries', 30.00),
    (103, 'Croissants', 'Bread',    20.00),
    (104, 'Brownies',   'Desserts', 25.00);

CREATE TABLE stores (store_id INT PRIMARY KEY, store_name VARCHAR, region VARCHAR);
INSERT INTO stores VALUES
    (201, 'Dough & Delight NY', 'North America'),
    (202, 'Dough & Delight CA', 'North America'),
    (203, 'Dough & Delight UK', 'Europe');

CREATE TABLE orders (order_id INT PRIMARY KEY, store_id INT, order_date DATE);
INSERT INTO orders VALUES
    (1, 201, DATE '2025-05-01'), (2, 201, DATE '2025-05-02'), (3, 202, DATE '2025-05-02'),
    (4, 203, DATE '2025-05-03'), (5, 203, DATE '2025-05-03'), (6, 202, DATE '2025-05-04');

CREATE TABLE order_details (order_id INT, product_id INT, quantity INT, unit_price DECIMAL(6,2));
INSERT INTO order_details VALUES
    (1, 101, 2, 25.00), (1, 102, 1, 30.00), (2, 103, 3, 20.00), (3, 101, 1, 25.00),
    (4, 102, 2, 30.00), (4, 104, 3, 25.00), (5, 101, 4, 25.00), (6, 103, 1, 20.00);

-- Шаг 2. Продажи по товарам в OLTP: три таблицы
SELECT p.product_name, SUM(d.quantity * d.unit_price) AS total_sales
FROM orders o
JOIN order_details d ON o.order_id = d.order_id
JOIN products p ON d.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sales DESC;

-- Шаг 3. ETL: строим star schema
CREATE TABLE dim_product AS
SELECT product_id, product_name, category FROM products;

CREATE TABLE dim_store AS
SELECT store_id, store_name, region FROM stores;

CREATE TABLE dim_date AS
SELECT strftime(d, '%Y%m%d')::INT AS date_id,
       d::DATE AS full_date,
       dayname(d) AS day_of_week,
       monthname(d) AS month_name,
       year(d) AS year
FROM generate_series(DATE '2025-05-01', DATE '2025-05-31', INTERVAL 1 DAY) t(d);

CREATE TABLE fact_sales AS
SELECT row_number() OVER (ORDER BY o.order_id, d.product_id) AS sale_id,
       d.product_id,
       o.store_id,
       strftime(o.order_date, '%Y%m%d')::INT AS date_id,
       d.quantity AS quantity_sold,
       d.quantity * d.unit_price AS total_sale_amount
FROM orders o
JOIN order_details d ON o.order_id = d.order_id;

-- Шаг 4. Проверяем: строк столько же, сумма та же
SELECT count(*) AS lines, sum(total_sale_amount) AS total FROM fact_sales;

-- Шаг 5. Тот же отчёт по звезде: один JOIN, сумма уже посчитана
SELECT p.product_name, SUM(f.total_sale_amount) AS total_sales
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sales DESC;

-- Шаг 6. Продажи по региону и дню недели
SELECT s.region, d.day_of_week, SUM(f.quantity_sold) AS total_quantity
FROM fact_sales f
JOIN dim_store s ON f.store_id = s.store_id
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY s.region, d.day_of_week
ORDER BY s.region, min(d.full_date);

-- Шаг 7. SCD Type 1: upsert
CREATE TABLE dim_product_scd1 (product_id INT PRIMARY KEY, product_name VARCHAR, price DECIMAL(6,2));
INSERT INTO dim_product_scd1 VALUES (93201, 'cupcake', 5.40), (7879, 'croissants', 8.20);

INSERT INTO dim_product_scd1 VALUES (93201, 'cupcake', 7.80)
ON CONFLICT (product_id) DO UPDATE SET price = excluded.price;

SELECT * FROM dim_product_scd1 ORDER BY product_id;

-- Шаг 8. SCD Type 2: start_date и end_date
CREATE TABLE dim_product_scd2 (product_id INT, product_name VARCHAR, price DECIMAL(6,2), start_date DATE, end_date DATE);
INSERT INTO dim_product_scd2 VALUES
    (93201, 'cupcake',    5.40, DATE '2024-11-13', NULL),
    (7879,  'croissants', 8.20, DATE '2024-08-24', NULL);

-- 4 января цена капкейка выросла до 7,80
UPDATE dim_product_scd2 SET end_date = DATE '2025-01-03'
WHERE product_id = 93201 AND end_date IS NULL;
INSERT INTO dim_product_scd2 VALUES (93201, 'cupcake', 7.80, DATE '2025-01-04', NULL);

SELECT * FROM dim_product_scd2 ORDER BY product_id, start_date;

-- Задание 1. Выручка по категориям
SELECT p.category, SUM(f.total_sale_amount) AS revenue
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- Задание 2. Цена капкейка на 20 декабря 2024
SELECT product_name, price
FROM dim_product_scd2
WHERE product_id = 93201
  AND DATE '2024-12-20' BETWEEN start_date AND coalesce(end_date, DATE '9999-12-31');

-- Задание 3. Incremental load: новый заказ
INSERT INTO orders VALUES (7, 201, DATE '2025-05-05');
INSERT INTO order_details VALUES (7, 104, 2, 25.00);

INSERT INTO fact_sales
SELECT (SELECT max(sale_id) FROM fact_sales) + row_number() OVER (ORDER BY o.order_id, d.product_id),
       d.product_id,
       o.store_id,
       strftime(o.order_date, '%Y%m%d')::INT,
       d.quantity,
       d.quantity * d.unit_price
FROM orders o
JOIN order_details d ON o.order_id = d.order_id
WHERE strftime(o.order_date, '%Y%m%d')::INT > (SELECT max(date_id) FROM fact_sales);

SELECT count(*) AS lines, sum(total_sale_amount) AS total FROM fact_sales;
