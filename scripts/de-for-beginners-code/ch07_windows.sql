-- Глава 7: окна потока на DuckDB. Запуск: duckdb < ch07_windows.sql
CREATE TABLE trades AS
SELECT * FROM (VALUES
    (1, 'AAA', TIMESTAMP '2025-01-15 10:00:05', TIMESTAMP '2025-01-15 10:00:06', 100),
    (2, 'AAA', TIMESTAMP '2025-01-15 10:00:40', TIMESTAMP '2025-01-15 10:00:41',  50),
    (3, 'AAA', TIMESTAMP '2025-01-15 10:00:55', TIMESTAMP '2025-01-15 10:01:08',  70),
    (4, 'AAA', TIMESTAMP '2025-01-15 10:01:10', TIMESTAMP '2025-01-15 10:01:11',  30),
    (5, 'AAA', TIMESTAMP '2025-01-15 10:00:58', TIMESTAMP '2025-01-15 10:01:20',  40),
    (6, 'AAA', TIMESTAMP '2025-01-15 10:01:50', TIMESTAMP '2025-01-15 10:01:52',  80),
    (7, 'AAA', TIMESTAMP '2025-01-15 10:02:10', TIMESTAMP '2025-01-15 10:02:11',  20)
) t(id, symbol, event_time, arrival_time, qty);

SELECT count(*) AS trades, min(event_time) AS first_event, max(event_time) AS last_event FROM trades;

-- tumbling: окна по 1 минуте, без пересечений
SELECT time_bucket(INTERVAL 1 MINUTE, event_time) AS window_start,
       count(*) AS trades, sum(qty) AS total_qty
FROM trades
GROUP BY window_start
ORDER BY window_start;

-- hopping: окно 2 минуты, шаг 1 минута, событие попадает в два окна
SELECT w AS window_start, count(*) AS trades, sum(qty) AS total_qty
FROM generate_series(TIMESTAMP '2025-01-15 09:59:00', TIMESTAMP '2025-01-15 10:02:00', INTERVAL 1 MINUTE) s(w)
JOIN trades ON event_time >= w AND event_time < w + INTERVAL 2 MINUTE
GROUP BY w
ORDER BY w;

-- sliding: для каждой сделки считаем сумму за последние 60 секунд
SELECT id, event_time,
       sum(qty) OVER (ORDER BY event_time RANGE BETWEEN INTERVAL 60 SECOND PRECEDING AND CURRENT ROW) AS qty_last_60s
FROM trades
ORDER BY event_time;

-- session: пауза больше 30 секунд закрывает сессию
WITH flagged AS (
    SELECT *, CASE WHEN event_time - lag(event_time) OVER (ORDER BY event_time) > INTERVAL 30 SECOND
                   THEN 1 ELSE 0 END AS new_session
    FROM trades
), numbered AS (
    SELECT *, sum(new_session) OVER (ORDER BY event_time) AS session_id FROM flagged
)
SELECT session_id, min(event_time) AS start_time, max(event_time) AS end_time, count(*) AS trades
FROM numbered
GROUP BY session_id
ORDER BY session_id;

-- watermark: окно закрывается через 5 секунд после конца, опоздавшие не попадают
SELECT window_start,
       count(*) FILTER (WHERE arrival_time <= window_start + INTERVAL 1 MINUTE + INTERVAL 5 SECOND) AS on_time,
       count(*) FILTER (WHERE arrival_time >  window_start + INTERVAL 1 MINUTE + INTERVAL 5 SECOND) AS late
FROM (SELECT *, time_bucket(INTERVAL 1 MINUTE, event_time) AS window_start FROM trades)
GROUP BY window_start
ORDER BY window_start;

-- задание 1: tumbling по 30 секунд
SELECT time_bucket(INTERVAL 30 SECOND, event_time) AS window_start, count(*) AS trades
FROM trades
GROUP BY window_start
ORDER BY window_start;

-- задание 2: session с паузой 60 секунд
WITH flagged AS (
    SELECT *, CASE WHEN event_time - lag(event_time) OVER (ORDER BY event_time) > INTERVAL 60 SECOND
                   THEN 1 ELSE 0 END AS new_session
    FROM trades
)
SELECT 1 + sum(new_session) AS sessions FROM flagged;

-- задание 3: watermark 10 секунд, сколько сделок опоздало
SELECT count(*) AS late_trades
FROM (SELECT *, time_bucket(INTERVAL 1 MINUTE, event_time) AS window_start FROM trades)
WHERE arrival_time > window_start + INTERVAL 1 MINUTE + INTERVAL 10 SECOND;
