-- ### SETUP
CREATE TABLE film (film_id INTEGER, title VARCHAR, release_year INTEGER);
INSERT INTO film VALUES
  (1, 'Casablanca', 1942), (2, 'Vertigo', 1958), (3, 'Psycho', 1960),
  (4, 'Rear Window', 1954), (5, 'The Apartment', 1960), (6, 'Metropolis', 1927);
CREATE TABLE category (category_id INTEGER, name VARCHAR);
INSERT INTO category VALUES (1, 'Drama'), (2, 'Thriller'), (3, 'Comedy');
-- у фильма 6 нет категории: left join оставит его с NULL
CREATE TABLE film_category (film_id INTEGER, category_id INTEGER);
INSERT INTO film_category VALUES (1, 1), (2, 2), (3, 2), (4, 2), (5, 3);
CREATE TABLE streams (stream_id INTEGER, film_id INTEGER, state VARCHAR, minutes INTEGER);
INSERT INTO streams VALUES
  (1, 1, 'CA', 95), (2, 2, 'CA', 120), (3, 2, 'NY', 110), (4, 3, 'NY', 60),
  (5, 3, 'TX', 105), (6, 4, 'TX', 80), (7, 5, 'NY', 90), (8, 6, 'CA', 40);
CREATE TABLE customers_raw (customer_id INTEGER, full_name VARCHAR, email VARCHAR,
                            date_of_birth VARCHAR, visits VARCHAR, city VARCHAR);
INSERT INTO customers_raw VALUES
  (1, 'Anna Petrova', 'anna@example.com', '03-14-1989', '34', 'Moscow'),
  (2, 'Ivan Sidorov', 'ivan@example.com', '11-02-1991', 'abc', 'Kazan'),
  (2, 'Ivan Sidorov', 'ivan@example.com', '11-02-1991', 'abc', 'Kazan'),
  (3, 'Olga Smirnova', NULL, '07-30-1985', '41', NULL),
  (4, 'Petr Orlov', 'petr@example.com', '01-09-1994', NULL, 'Moscow');
CREATE TABLE orders_cdc (op VARCHAR, order_id INTEGER, status VARCHAR, amount INTEGER, changed_at TIMESTAMP);
INSERT INTO orders_cdc VALUES
  ('I', 1, 'new',     100, '2026-12-01 10:00'),
  ('I', 2, 'new',     250, '2026-12-01 10:05'),
  ('U', 1, 'paid',    100, '2026-12-01 12:00'),
  ('I', 3, 'new',      75, '2026-12-01 12:30'),
  ('U', 1, 'shipped', 100, '2026-12-02 09:00'),
  ('D', 2, 'new',     250, '2026-12-02 11:00');
-- ### CHECK
SELECT (SELECT count(*) FROM film) AS films, (SELECT count(*) FROM streams) AS streams,
       (SELECT count(*) FROM customers_raw) AS customers, (SELECT count(*) FROM orders_cdc) AS cdc_rows;
-- ### TASK1
CREATE TABLE film_denorm AS
SELECT f.film_id, f.title, f.release_year, c.name AS category_name
FROM film f
LEFT JOIN film_category fc USING (film_id)
LEFT JOIN category c USING (category_id);

CREATE TABLE streaming_films AS
SELECT s.stream_id, s.state, s.minutes, d.title, d.category_name
FROM streams s
LEFT JOIN film_denorm d USING (film_id);

-- проверка: join не должен размножить строки (ожидаем 0 строк)
SELECT film_id, count(*) FROM film_denorm GROUP BY film_id HAVING count(*) > 1;
-- ### TASK1B
CREATE TABLE minutes_by_category AS
SELECT coalesce(category_name, 'unknown') AS category_name, state,
       count(*) AS streams, sum(minutes) AS total_minutes
FROM streaming_films
GROUP BY ALL;
SELECT * FROM minutes_by_category ORDER BY total_minutes DESC, category_name, state;
-- ### TASK2
CREATE TABLE customers_clean AS
SELECT DISTINCT
  customer_id,
  left(sha256('demo-salt' || full_name), 12) AS name_token,
  left(sha256('demo-salt' || email), 12) AS email_token,
  strptime(date_of_birth, '%m-%d-%Y')::DATE AS birthdate,
  coalesce(try_cast(visits AS INTEGER),
           (SELECT round(median(try_cast(visits AS INTEGER)))::INTEGER FROM customers_raw)) AS visits,
  coalesce(city, 'unknown') AS city
FROM customers_raw;
SELECT * FROM customers_clean ORDER BY customer_id;
-- ### TASK3
CREATE VIEW orders_now AS
SELECT order_id, status, amount, changed_at
FROM (
  SELECT *, row_number() OVER (PARTITION BY order_id ORDER BY changed_at DESC) AS rn
  FROM orders_cdc
)
WHERE rn = 1 AND op <> 'D';
SELECT * FROM orders_now ORDER BY order_id;
