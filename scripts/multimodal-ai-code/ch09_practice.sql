-- Глава 9: практика в DuckDB. Весь файл идёт одной сессией сверху вниз.

-- Шаг 1. Запросы к модели: класс, длина ответа, задержка
CREATE TABLE requests AS
SELECT i AS id,
       CASE i % 10 WHEN 0 THEN 'icu_alert' WHEN 1 THEN 'icu_alert'
                   WHEN 2 THEN 'clinician' WHEN 3 THEN 'clinician' WHEN 4 THEN 'clinician' WHEN 5 THEN 'clinician'
                   ELSE 'audit' END AS query_class,
       40 + (i * 37) % 300 AS tokens_out,
       (i * 53) % 100 + CASE i % 10 WHEN 0 THEN 60 WHEN 1 THEN 60
                                   WHEN 2 THEN 150 WHEN 3 THEN 150 WHEN 4 THEN 150 WHEN 5 THEN 150
                                   ELSE 600 END AS latency_ms
FROM generate_series(1, 200) t(i);

-- Шаг 1b. Снимки: возраст, использованы ли в обучении, размер в ГБ
CREATE TABLE studies AS
SELECT i AS study_id,
       (i * 7) % 45 AS age_days,
       (i % 4 = 0) AS used_in_training,
       4 + (i % 3) AS size_gb
FROM generate_series(1, 120) t(i);

-- Шаг 1c. Окна потока: события по modality и маркеры конца окна
CREATE TABLE window_events AS
SELECT * FROM (VALUES
  ('w1','icu'),('w1','scan'),('w1','note'),
  ('w2','icu'),('w2','scan'),
  ('w3','icu'),('w3','scan'),('w3','note')) t(window_id, modality);
CREATE TABLE markers AS SELECT * FROM (VALUES ('w1'),('w3')) t(window_id);

-- Шаг 2. Проверка: 200 запросов, 120 снимков
SELECT (SELECT count(*) FROM requests) AS requests, (SELECT count(*) FROM studies) AS studies;

-- Задание 1. Tiering: сколько запросов в каждом tier и какой p95 задержки
SELECT CASE query_class WHEN 'icu_alert' THEN 'tier 1' WHEN 'clinician' THEN 'tier 2' ELSE 'tier 3' END AS tier,
       count(*) AS n,
       round(quantile_cont(latency_ms, 0.95)) AS p95_ms
FROM requests GROUP BY 1 ORDER BY 1;

-- Задание 2. Storage: сколько ГБ уйдёт в nearline (7+ дней) и coldline (30+ дней), если снимок не нужен для обучения
SELECT CASE WHEN used_in_training THEN 'hot'
            WHEN age_days >= 30 THEN 'coldline'
            WHEN age_days >= 7 THEN 'nearline'
            ELSE 'hot' END AS storage_class,
       count(*) AS studies, sum(size_gb) AS gb
FROM studies GROUP BY 1 ORDER BY 1;

-- Задание 3. Готовность окна: маркер есть и есть все три modality
SELECT e.window_id,
       list_sort(list(e.modality)) AS modalities,
       m.window_id IS NOT NULL AS has_marker,
       list_has_all(list(e.modality), ['icu','scan','note']) AS complete,
       (m.window_id IS NOT NULL AND list_has_all(list(e.modality), ['icu','scan','note'])) AS batch_may_read
FROM window_events e LEFT JOIN markers m USING (window_id)
GROUP BY e.window_id, m.window_id ORDER BY 1;
