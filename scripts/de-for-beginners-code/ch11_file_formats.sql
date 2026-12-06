-- Шаг 1. Таблица событий: 100 000 строк, данные строим сами и без random
CREATE TABLE events AS
SELECT
  i AS event_id,
  i % 5000 AS user_id,
  ['US', 'DE', 'FR', 'IN', 'BR'][i % 5 + 1] AS country,
  ['view', 'click', 'buy'][i % 3 + 1] AS event_type,
  round((i * 7 % 1000) / 10.0, 1) AS amount
FROM generate_series(1, 100000) t(i);

-- Шаг 2. Пишем одни данные в двух форматах
COPY events TO 'events.csv' (HEADER);
COPY events TO 'events.parquet' (FORMAT parquet);

SELECT regexp_extract(filename, '[^/]+$') AS file, size
FROM read_blob('events.*')
ORDER BY file;

-- Шаг 3. Parquet читает только нужные колонки
SELECT country, count(*) AS events, round(sum(amount), 1) AS total
FROM 'events.parquet'
GROUP BY country
ORDER BY country;

-- Задание 1. Статистика колонки внутри файла
SELECT path_in_schema AS column_name, stats_min, stats_max, compression
FROM parquet_metadata('events.parquet')
ORDER BY column_name;

-- Задание 2. Word count в SQL: map, shuffle и reduce в одном запросе
WITH lines(line) AS (VALUES ('Deer Bear River'), ('Car Car River'), ('Deer Car Bear')),
mapped AS (SELECT unnest(string_split(line, ' ')) AS word FROM lines)
SELECT word, count(*) AS cnt
FROM mapped
GROUP BY word
ORDER BY word;
