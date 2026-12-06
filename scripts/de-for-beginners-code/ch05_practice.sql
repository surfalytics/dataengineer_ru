-- Шаг 1
CREATE TABLE orders_flat AS
SELECT * FROM (VALUES
    (1001, 1, 'Jessica', '405 Whitehouse St, NY, USA', 'Laptop',     1, DATE '2024-11-20'),
    (1002, 2, 'Lily',    '456 Elm St, LA, USA',        'Smartphone', 2, DATE '2024-11-21'),
    (1003, 1, 'Jessica', '405 Whitehouse St, NY, USA', 'Headphones', 1, DATE '2024-11-22'),
    (1004, 3, 'Ben',     '789 Oak St, Chicago, USA',   'Laptop',     1, DATE '2024-11-22')
) t(order_id, customer_id, customer_name, customer_address, product_name, quantity, order_date);

SELECT customer_name, count(*) AS copies_of_address
FROM orders_flat
GROUP BY customer_name
ORDER BY customer_name;
-- Шаг 2
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name        VARCHAR NOT NULL,
    address     VARCHAR NOT NULL
);
INSERT INTO customers
SELECT DISTINCT customer_id, customer_name, customer_address FROM orders_flat;

CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers (customer_id),
    product_name VARCHAR NOT NULL,
    quantity     INTEGER CHECK (quantity > 0),
    order_date   DATE
);
INSERT INTO orders
SELECT order_id, customer_id, product_name, quantity, order_date FROM orders_flat;

UPDATE customers SET address = '12 Pine St, Boston, USA' WHERE customer_id = 1;

SELECT o.order_id, c.name, c.address
FROM orders o
JOIN customers c USING (customer_id)
WHERE c.customer_id = 1
ORDER BY o.order_id;
-- Шаг 3
SELECT count(*) AS orphan_orders
FROM orders o
LEFT JOIN customers c USING (customer_id)
WHERE c.customer_id IS NULL;
-- Шаг 4
CREATE INDEX idx_orders_customer ON orders (customer_id);

CREATE VIEW orders_report AS
SELECT o.order_id, c.name, o.product_name, o.quantity, o.order_date
FROM orders o
JOIN customers c USING (customer_id);

SELECT * FROM orders_report ORDER BY order_id;
-- Задание 1
CREATE TABLE student_courses_flat AS
SELECT * FROM (VALUES
    (1, 'CS 101', 'Programming', 'Dr. Smith'),
    (1, 'CS 102', 'Networking',  'Mrs. Logan'),
    (2, 'CS 101', 'Programming', 'Dr. Smith')
) t(student_id, course_id, course_name, instructor);
-- Решение 1
CREATE TABLE courses AS
SELECT DISTINCT course_id, course_name, instructor FROM student_courses_flat;

CREATE TABLE enrollments AS
SELECT student_id, course_id FROM student_courses_flat;

UPDATE courses SET instructor = 'Dr. Brown' WHERE course_id = 'CS 101';

SELECT e.student_id, e.course_id, c.instructor
FROM enrollments e
JOIN courses c USING (course_id)
ORDER BY e.student_id, e.course_id;
-- Задание 2
CREATE TABLE sales AS
SELECT i AS sale_id,
       DATE '2024-01-01' + (i % 90)::INTEGER AS sale_date,
       (i % 7 + 1) * 10 AS amount
FROM range(1, 1001) t(i);

CREATE TABLE sales_by_month AS
SELECT month(sale_date) AS sale_month, sum(amount) AS total
FROM sales
GROUP BY sale_month;

INSERT INTO sales VALUES (1001, DATE '2024-01-15', 500);
-- Решение 2
SELECT s.sale_month, s.total AS snapshot_total, live.total AS live_total
FROM sales_by_month s
JOIN (SELECT month(sale_date) AS sale_month, sum(amount) AS total
      FROM sales GROUP BY sale_month) live USING (sale_month)
ORDER BY s.sale_month;

CREATE OR REPLACE TABLE sales_by_month AS
SELECT month(sale_date) AS sale_month, sum(amount) AS total
FROM sales
GROUP BY sale_month;

SELECT total FROM sales_by_month WHERE sale_month = 1;
