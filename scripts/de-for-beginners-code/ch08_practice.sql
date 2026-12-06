-- Глава 8. Проверки качества данных в DuckDB. Блоки идут по порядку.

-- Шаг 1. Создаём таблицы
CREATE TABLE customers AS SELECT * FROM (VALUES
  (1, 'Anna',  'Lee',  '111-11-1111', 'anna@mail.com'),
  (2, NULL,    'Kim',  '222-22-2222', NULL),
  (3, 'Maria', NULL,   NULL,          'maria@mail.com'),
  (4, 'Oleg',  'Park', '444-44-4444', 'oleg@mail.com'),
  (5, 'Anna',  'Lee',  '111-11-1111', 'anna@mail.com'),
  (6, 'Ivan',  'Roy',  '666-66-6666', 'ivan@mail.com'),
  (7, 'Eva',   NULL,   '777-77-7777', 'eva@mail.com'),
  (8, 'Tom',   'Fox',  NULL,          'tom@mail.com')
) AS t(customer_id, first_name, last_name, ssn, email);

CREATE TABLE orders AS SELECT * FROM (VALUES
  (1001, 1, 50.00),
  (1002, 2, 20.00),
  (1003, 4, 75.50),
  (1004, 9, 10.00),
  (1005, 99, 30.00),
  (1006, 6, 15.25)
) AS t(order_id, customer_id, amount);

CREATE TABLE students AS SELECT * FROM (VALUES
  (101, 'Alice Green', 18, DATE '2006-12-05', 'A'),
  (102, 'Bob White',   -3, DATE '2029-01-15', 'B'),
  (103, 'Jane Doe',    20, DATE '2004-09-10', 'X')
) AS t(student_id, name, age, birth_date, grade);

-- Шаг 2. Проверяем
SELECT (SELECT count(*) FROM customers) AS customers,
       (SELECT count(*) FROM orders)    AS orders,
       (SELECT count(*) FROM students)  AS students;

-- Задание 1. Полнота: score по каждому полю и общий
WITH scores AS (
  SELECT 1 AS n, 'first_name' AS field, count(*) AS total, count(*) - count(first_name) AS missing,
         round(100.0 * count(first_name) / count(*), 1) AS score FROM customers
  UNION ALL
  SELECT 2, 'last_name', count(*), count(*) - count(last_name),
         round(100.0 * count(last_name) / count(*), 1) FROM customers
  UNION ALL
  SELECT 3, 'ssn', count(*), count(*) - count(ssn),
         round(100.0 * count(ssn) / count(*), 1) FROM customers
  UNION ALL
  SELECT 4, 'email', count(*), count(*) - count(email),
         round(100.0 * count(email) / count(*), 1) FROM customers
)
SELECT field, total, missing, score
FROM (SELECT * FROM scores
      UNION ALL
      SELECT 5, 'ИТОГО', NULL, NULL, round(avg(score), 2) FROM scores)
ORDER BY n;

-- Задание 2. Согласованность и уникальность
SELECT o.order_id, o.customer_id
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

SELECT ssn, count(*) AS record_count
FROM customers
WHERE ssn IS NOT NULL
GROUP BY ssn
HAVING count(*) > 1;

-- Задание 3. Валидность
SELECT student_id, name,
       age NOT BETWEEN 1 AND 120                   AS bad_age,
       birth_date > current_date                   AS future_birth,
       grade NOT IN ('A', 'B', 'C', 'D', 'F')      AS bad_grade
FROM students
WHERE bad_age OR future_birth OR bad_grade;
