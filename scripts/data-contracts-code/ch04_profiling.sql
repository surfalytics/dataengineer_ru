-- @setup
-- Таблица заказов за 10 дней. По 12 строк в день, 3 организации.
-- С 7-го дня у организации 3 поле status приходит пустым: команда приложения изменила код.
CREATE TABLE orders AS
SELECT
  i AS order_id,
  DATE '2026-03-01' + CAST(i // 12 AS INTEGER) AS order_date,
  1 + i % 3 AS org_id,
  10 + (i * 7) % 50 AS amount,
  CASE WHEN (DATE '2026-03-01' + CAST(i // 12 AS INTEGER)) >= DATE '2026-03-07' AND i % 3 = 2
       THEN NULL ELSE 'paid' END AS status
FROM range(0, 120) t(i);
-- @timeline
-- Профилирование, шаг 1: сколько строк в день. Скачков нет.
SELECT order_date, count(*) AS rows_per_day FROM orders GROUP BY order_date ORDER BY order_date LIMIT 4;
-- @null_pattern
-- Шаг 2: доля пропусков в status по дням. Видно, когда началась проблема.
SELECT order_date, round(100.0 * count(*) FILTER (WHERE status IS NULL) / count(*), 1) AS status_null_pct
FROM orders GROUP BY order_date ORDER BY order_date;
-- @by_org
-- Шаг 3: срез по организациям с 7-го дня. Проблема только у организации 3.
SELECT org_id, count(*) AS rows, count(*) FILTER (WHERE status IS NULL) AS null_status
FROM orders WHERE order_date >= DATE '2026-03-07' GROUP BY org_id ORDER BY org_id;
-- @contract_rule
-- Из профиля делаем правило контракта: status обязателен. Проверка возвращает нарушителей.
SELECT order_date, org_id, count(*) AS violations
FROM orders WHERE status IS NULL GROUP BY ALL ORDER BY order_date LIMIT 3;
