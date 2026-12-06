-- Шаг 1. Таблицы: первичные ключи, внешний ключ, CHECK
CREATE TABLE customer (
    customer_id INTEGER PRIMARY KEY,
    name        VARCHAR NOT NULL,
    email       VARCHAR UNIQUE
);
CREATE TABLE orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customer (customer_id),
    order_date  DATE,
    amount      DECIMAL(8, 2)
);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name       VARCHAR,
    stock      INTEGER CHECK (stock >= 0)
);

INSERT INTO customer VALUES
    (1, 'Daniella Peters',  'daniellap@example.com'),
    (2, 'Ashley Smith',     'ashley@example.com'),
    (3, 'Gabriella Hudson', 'gabriella@example.com');
INSERT INTO orders VALUES
    (101, 1, DATE '2024-01-01', 200),
    (102, 1, DATE '2024-01-05', 250),
    (103, 2, DATE '2024-01-03', 150);
INSERT INTO products VALUES (1, 'Glow Serum', 10), (2, 'Face Cream', 5);

-- Шаг 2. Внешний ключ связывает заказы с клиентами
SELECT c.name, o.order_id, o.order_date, o.amount
FROM orders AS o
JOIN customer AS c ON c.customer_id = o.customer_id
ORDER BY o.order_id;

-- Шаг 3. Транзакция с COMMIT: оба UPDATE сохраняются вместе
BEGIN TRANSACTION;
UPDATE products SET stock = stock - 2 WHERE product_id = 1;
UPDATE products SET stock = stock - 1 WHERE product_id = 2;
COMMIT;
SELECT product_id, name, stock FROM products ORDER BY product_id;

-- Шаг 4. Транзакция с ROLLBACK: изменения отменены
BEGIN TRANSACTION;
UPDATE products SET stock = stock - 5 WHERE product_id = 1;
ROLLBACK;
SELECT product_id, name, stock FROM products ORDER BY product_id;

-- Шаг 5. Документы с разными полями (JSON)
CREATE TABLE docs (doc JSON);
INSERT INTO docs VALUES
    ('{"_id": "product1", "name": "Wireless Mouse", "price": 29.99, "features": ["Wireless", "Ergonomic"]}'),
    ('{"_id": "product2", "name": "Smartphone", "price": 599.99, "color": "Black", "brand": "BrandX"}');
SELECT doc->>'name' AS name, doc->>'color' AS color, doc->>'brand' AS brand
FROM docs
ORDER BY doc->>'_id';

-- Задание 1. Сумма заказов на клиента (клиент без заказов получает 0)
SELECT c.name, COALESCE(SUM(o.amount), 0) AS total
FROM customer AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.name
ORDER BY c.name;

-- Задание 2. Новый столбец (ALTER) и его заполнение (UPDATE)
ALTER TABLE customer ADD COLUMN phone VARCHAR;
UPDATE customer SET phone = '555-0125' WHERE customer_id = 1;
SELECT customer_id, name, phone FROM customer ORDER BY customer_id;

-- Задание 3. Склад: списываем товары, затем проверяем остаток
BEGIN TRANSACTION;
UPDATE products SET stock = stock - 3 WHERE product_id = 2;
SELECT stock FROM products WHERE product_id = 2;
ROLLBACK;
SELECT stock FROM products WHERE product_id = 2;
