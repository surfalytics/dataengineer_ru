-- Глава 12: стоимость хранения и вычислений в облаке (DuckDB)
-- Шаг 1. Создаём 20 объектов в хранилище
CREATE TABLE objects AS
SELECT i AS object_id,
       10 + (i * 37) % 90 AS size_gb,
       (i * 13) % 150 AS age_days
FROM generate_series(1, 20) AS t(i);

-- Шаг 2. Проверяем
SELECT count(*) AS objects, sum(size_gb) AS total_gb, min(age_days) AS min_age, max(age_days) AS max_age
FROM objects;

-- Шаг 3. Правила жизненного цикла и цены (цены учебные)
CREATE TABLE prices AS
SELECT * FROM (VALUES ('hot', 0.023), ('cold', 0.004), ('archive', 0.001)) AS p(tier, usd_per_gb_month);

CREATE VIEW tiered AS
SELECT o.*,
       CASE WHEN age_days < 30 THEN 'hot'
            WHEN age_days < 90 THEN 'cold'
            ELSE 'archive' END AS tier
FROM objects AS o;

SELECT t.tier,
       count(*) AS objects,
       sum(t.size_gb) AS gb,
       round(sum(t.size_gb * p.usd_per_gb_month), 2) AS usd_per_month
FROM tiered AS t JOIN prices AS p USING (tier)
GROUP BY t.tier
ORDER BY usd_per_month DESC;

-- Задание 1. Сколько платили бы без правил: всё в hot
SELECT round(sum(size_gb) * 0.023, 2) AS all_hot_usd,
       round((SELECT sum(t.size_gb * p.usd_per_gb_month) FROM tiered t JOIN prices p USING (tier)), 2) AS with_lifecycle_usd
FROM objects;

-- Задание 2. Какие объекты можно удалить, если archive хранить не нужно
SELECT object_id, size_gb, age_days FROM tiered WHERE tier = 'archive' ORDER BY age_days DESC;

-- Задание 3. Модели оплаты: цена за месяц при разной загрузке
SELECT hours_used,
       round(hours_used * 0.10, 2) AS on_demand,
       round(730 * 0.06, 2) AS reserved,
       round(hours_used * 0.03, 2) AS spot,
       CASE WHEN hours_used * 0.10 < 730 * 0.06 THEN 'on-demand' ELSE 'reserved' END AS cheaper_stable
FROM (VALUES (100), (300), (400), (600), (730)) AS w(hours_used)
ORDER BY hours_used;
