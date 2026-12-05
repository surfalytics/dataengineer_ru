-- @setup
-- Отзывы Kelp в OLTP: правка отзыва пишется новой строкой
CREATE TABLE reviews AS
SELECT * FROM (VALUES
  (1, 1, 5, TIMESTAMP '2025-01-05 10:00:00'),
  (2, 2, 4, TIMESTAMP '2025-01-07 18:30:00'),
  (3, 1, 2, TIMESTAMP '2025-02-01 09:15:00')
) t(review_id, user_id, stars, created_at);
-- Источники данных: owner NULL значит, что владельца нет
CREATE TABLE sources AS
SELECT * FROM (VALUES
  ('orders_db', 'team-orders'), ('payments_db', 'team-payments'), ('crm_export', 'team-sales'),
  ('web_events', NULL), ('app_events', NULL), ('ads_costs', NULL), ('fx_rates', NULL),
  ('promo_codes', NULL), ('returns_csv', NULL), ('legacy_dump', NULL)
) t(source_name, owner);
CREATE TABLE dashboard_sources AS
SELECT 'cfo_dashboard' AS dashboard, source_name FROM sources
UNION ALL SELECT 'orders_report', source_name FROM sources WHERE source_name IN ('orders_db', 'payments_db');
-- Журнал инцидентов: когда началось, когда заметили, когда починили
CREATE TABLE incidents AS
SELECT * FROM (VALUES
  (1, TIMESTAMP '2025-01-10 08:00:00', TIMESTAMP '2025-01-10 14:00:00', TIMESTAMP '2025-01-11 10:00:00'),
  (2, TIMESTAMP '2025-02-03 02:00:00', TIMESTAMP '2025-02-05 09:00:00', TIMESTAMP '2025-02-06 09:00:00'),
  (3, TIMESTAMP '2025-03-20 12:00:00', TIMESTAMP '2025-03-20 13:00:00', TIMESTAMP '2025-03-20 17:00:00'),
  (4, TIMESTAMP '2025-04-15 06:00:00', TIMESTAMP '2025-04-15 07:00:00', TIMESTAMP '2025-04-15 11:00:00'),
  (5, TIMESTAMP '2025-05-22 09:00:00', TIMESTAMP '2025-05-22 09:30:00', TIMESTAMP '2025-05-22 12:30:00')
) t(incident_id, started_at, detected_at, resolved_at);
-- @stars
WITH ranked AS (
  SELECT stars,
         row_number() OVER (PARTITION BY user_id ORDER BY created_at DESC) AS rn_last,
         row_number() OVER (PARTITION BY user_id ORDER BY created_at) AS rn_first
  FROM reviews
)
SELECT round(avg(stars), 2) AS all_rows,
       round(avg(stars) FILTER (WHERE rn_last = 1), 2) AS latest_per_user,
       round(avg(stars) FILTER (WHERE rn_first = 1), 2) AS first_per_user
FROM ranked;
-- @ownership
SELECT d.dashboard,
       count(*) AS sources_total,
       count(s.owner) AS sources_owned,
       round(100.0 * count(s.owner) / count(*), 0) AS ownership_pct
FROM dashboard_sources d
JOIN sources s USING (source_name)
GROUP BY d.dashboard
ORDER BY d.dashboard;
-- @downtime
SELECT date_trunc('quarter', started_at)::DATE AS quarter,
       count(*) AS incidents,
       round(avg(epoch(detected_at - started_at)) / 3600, 1) AS mttd_hours,
       round(avg(epoch(resolved_at - detected_at)) / 3600, 1) AS mttr_hours,
       round(sum(epoch(resolved_at - started_at)) / 3600, 1) AS downtime_hours
FROM incidents
GROUP BY 1
ORDER BY 1;
-- @task1
SELECT d.source_name
FROM dashboard_sources d
JOIN sources s USING (source_name)
WHERE d.dashboard = 'cfo_dashboard' AND s.owner IS NULL
ORDER BY d.source_name;
-- @task2
SELECT incident_id, round(epoch(detected_at - started_at) / 3600, 1) AS hours_to_detect
FROM incidents
ORDER BY hours_to_detect DESC
LIMIT 1;
