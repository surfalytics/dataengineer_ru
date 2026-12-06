-- Все запросы главы 4 (Data Engineering for Beginners) для DuckDB.
-- Запуск: duckdb < ch04_sql_examples.sql

CREATE TABLE customers (
    customer_id   INT PRIMARY KEY,
    customer_name VARCHAR,
    status        VARCHAR
);
INSERT INTO customers VALUES
    (1, 'Ada Herbert', 'Gold'), (2, 'Grace Turing', 'Gold'),
    (3, 'Alan Hopper', 'Bronze'), (4, 'Margaret Bill', 'Silver');

CREATE TABLE orders (
    order_id         INT PRIMARY KEY,
    customer_id      INT,
    total_amount     DECIMAL(10, 2),
    shipping_country VARCHAR,
    payment_method   VARCHAR,
    shipped_date     DATE
);
INSERT INTO orders VALUES
    (101, 1, 200.00, 'USA',    'Credit', '2025-01-02'),
    (102, 1, 100.00, 'UK',     'Credit', '2025-02-15'),
    (103, 2, 400.00, 'USA',    'Coupon', '2025-01-30'),
    (104, 5, 150.00, 'Canada', 'Credit', NULL);

SELECT * FROM orders;

SELECT order_id, total_amount AS amount_paid
FROM orders;

SELECT order_id, total_amount
FROM orders
WHERE total_amount > 100;

SELECT order_id, payment_method FROM orders WHERE payment_method LIKE 'Credit%';
SELECT customer_name FROM customers WHERE customer_name LIKE '_da%';
SELECT customer_name, status FROM customers WHERE status IN ('Gold', 'Bronze');
SELECT order_id, shipped_date FROM orders
WHERE shipped_date BETWEEN '2025-01-01' AND '2025-01-31';

SELECT order_id, shipping_country, payment_method
FROM orders
WHERE payment_method = 'Credit' AND shipping_country = 'USA';

SELECT order_id, payment_method FROM orders WHERE NOT payment_method = 'Credit';

SELECT order_id, shipped_date FROM orders WHERE shipped_date IS NULL;

SELECT order_id, total_amount FROM orders ORDER BY total_amount DESC LIMIT 2;
SELECT order_id, shipped_date FROM orders ORDER BY shipped_date DESC NULLS LAST;

SELECT COUNT(*)          AS orders_cnt,
       SUM(total_amount) AS revenue,
       AVG(total_amount) AS avg_order,
       MIN(total_amount) AS min_order,
       MAX(total_amount) AS max_order
FROM orders;

SELECT shipping_country, COUNT(*) AS order_count
FROM orders
GROUP BY shipping_country
ORDER BY shipping_country;

SELECT customer_id, SUM(total_amount) AS total_spent
FROM orders
GROUP BY customer_id
HAVING SUM(total_amount) > 200
ORDER BY customer_id;

SELECT o.order_id, c.customer_name, o.total_amount
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
ORDER BY o.order_id;

SELECT c.customer_id, c.customer_name, o.order_id, o.total_amount
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
ORDER BY c.customer_id, o.order_id;

SELECT c.customer_name, o.order_id, o.total_amount
FROM customers c
RIGHT JOIN orders o ON c.customer_id = o.customer_id
ORDER BY o.order_id;

SELECT c.customer_name, o.order_id, o.total_amount
FROM customers c
FULL OUTER JOIN orders o ON c.customer_id = o.customer_id
ORDER BY c.customer_id NULLS LAST, o.order_id;

SELECT c.customer_name, o.order_id, o.total_amount
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.total_amount = (SELECT MAX(total_amount) FROM orders);

WITH avg_order AS (
    SELECT AVG(total_amount) AS average_amount FROM orders
)
SELECT o.order_id, o.total_amount
FROM orders o, avg_order a
WHERE o.total_amount >= a.average_amount;

SELECT customer_id FROM customers UNION     SELECT customer_id FROM orders ORDER BY customer_id;
SELECT customer_id FROM customers INTERSECT SELECT customer_id FROM orders ORDER BY customer_id;
SELECT customer_id FROM customers EXCEPT    SELECT customer_id FROM orders ORDER BY customer_id;
SELECT COUNT(*) AS union_all_rows FROM (
    SELECT customer_id FROM customers UNION ALL SELECT customer_id FROM orders
);

CREATE TABLE staff_sales AS
SELECT * FROM (VALUES
    ('David', 'West', 900), ('Eve', 'West', 800), ('Frank', 'West', 800), ('Grace', 'West', 700),
    ('Bob', 'East', 600), ('Alice', 'East', 500), ('Charlie', 'East', 500), ('Hannah', 'East', 400)
) t(employee, region, sales);

SELECT employee, region, sales,
       ROW_NUMBER() OVER (PARTITION BY region ORDER BY sales DESC, employee) AS row_num,
       RANK()       OVER (PARTITION BY region ORDER BY sales DESC)           AS rnk,
       DENSE_RANK() OVER (PARTITION BY region ORDER BY sales DESC)           AS dense_rnk
FROM staff_sales
ORDER BY region DESC, sales DESC, employee;

SELECT employee, region, sales,
       SUM(sales) OVER (PARTITION BY region) AS total_region,
       AVG(sales) OVER (PARTITION BY region) AS avg_region
FROM staff_sales
ORDER BY region DESC, sales DESC, employee;

CREATE TABLE monthly_sales AS
SELECT * FROM (VALUES
    (DATE '2025-01-01', 1000), (DATE '2025-02-01', 1200), (DATE '2025-03-01', 1100)
) t(month_start, sales);

SELECT month_start, sales,
       LAG(sales)  OVER (ORDER BY month_start) AS prev_sales,
       LEAD(sales) OVER (ORDER BY month_start) AS next_sales
FROM monthly_sales;

SELECT (SELECT COUNT(*) FROM customers) AS customers_cnt,
       (SELECT COUNT(*) FROM orders)    AS orders_cnt,
       (SELECT COUNT(*) FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL)    AS orphan_orders;

SELECT c.customer_name
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;

SELECT customer_name FROM customers
WHERE customer_id IN (
    SELECT customer_id FROM customers EXCEPT SELECT customer_id FROM orders
)
ORDER BY customer_id;

SELECT order_id, customer_id, total_amount,
       ROUND(100 * total_amount / SUM(total_amount) OVER (PARTITION BY customer_id), 1) AS share_pct
FROM orders
ORDER BY order_id;

WITH ranked AS (
    SELECT order_id, customer_id, total_amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY total_amount DESC) AS rn
    FROM orders
)
SELECT order_id, customer_id, total_amount
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
