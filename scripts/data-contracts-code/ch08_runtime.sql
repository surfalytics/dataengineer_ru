-- @setup
-- Сырые события маркетплейса: id, тип, время, платформа, email, провинция
CREATE TABLE raw_events AS
SELECT * FROM (VALUES
  (1, 'click',   TIMESTAMP '2024-10-01 10:00:00', 'web',     'ana@example.com',  'Madrid'),
  (2, 'publish', TIMESTAMP '2024-10-01 10:05:00', 'ios',     'luis@example.com', 'Sevilla'),
  (3, 'delete',  TIMESTAMP '2024-10-01 10:09:00', 'android', 'eva@example.com',  'Madrid'),
  (4, 'click',   TIMESTAMP '2024-10-01 10:12:00', 'tv',      'sam@example.com',  'Girona'),
  (5, 'purchase',TIMESTAMP '2024-10-01 10:15:00', 'web',     'mia@example.com',  'Madrid'),
  (6, NULL,      TIMESTAMP '2024-10-01 10:20:00', 'web',     'leo@example.com',  'Sevilla'),
  (7, 'click',   TIMESTAMP '2024-10-01 10:25:00', 'ios',     'ada@example.com',  'Girona'),
  (8, 'click',   TIMESTAMP '2024-09-30 23:50:00', 'web',     'kai@example.com',  'Madrid')
) t(event_id, event_type, event_time, platform, email, province);
-- Сырые изменения строк из базы (CDC) и смысловые события (semantic events)
CREATE TABLE shipment_cdc AS
SELECT * FROM (VALUES
  (101, 'in_progress', TIMESTAMP '2024-10-01 09:00:00'),
  (101, 'canceled',    TIMESTAMP '2024-10-01 11:30:00'),
  (102, 'in_progress', TIMESTAMP '2024-10-01 09:10:00'),
  (102, 'canceled',    TIMESTAMP '2024-10-01 09:40:00')
) t(shipment_id, status, changed_at);
CREATE TABLE shipment_events AS
SELECT * FROM (VALUES
  (101, 'ShipmentCanceled', 'shipper_request'),
  (102, 'ShipmentCanceled', 'duplicate_booking')
) t(shipment_id, event_type, reason);
-- @cdc
SELECT count(DISTINCT shipment_id) AS canceled_by_cdc
FROM shipment_cdc WHERE status = 'canceled';
-- @semantic
SELECT shipment_id, reason,
       reason = 'shipper_request' AS lost_demand
FROM shipment_events WHERE event_type = 'ShipmentCanceled'
ORDER BY shipment_id;
-- @quarantine
CREATE TABLE events_checked AS
SELECT *,
  CASE
    WHEN event_id IS NULL THEN 'нет event_id'
    WHEN event_type IS NULL OR event_type NOT IN ('click', 'publish', 'delete') THEN 'event_type вне контракта'
    WHEN platform IS NULL OR platform NOT IN ('web', 'ios', 'android') THEN 'platform вне контракта'
    WHEN event_time IS NULL THEN 'нет event_time'
  END AS violation
FROM raw_events;
-- Запись в обе таблицы в одной транзакции: либо всё, либо ничего
BEGIN;
CREATE TABLE events_clean AS SELECT * EXCLUDE (violation) FROM events_checked WHERE violation IS NULL;
CREATE TABLE events_quarantine AS SELECT event_id, event_type, platform, violation FROM events_checked WHERE violation IS NOT NULL;
COMMIT;
SELECT violation, count(*) AS n FROM events_quarantine GROUP BY violation ORDER BY violation;
-- @pii
-- email аналитике не нужен: удаляем. province нужна, но хранится отдельно
CREATE TABLE events_analytics AS SELECT event_id, event_type, event_time, platform FROM events_clean;
CREATE TABLE events_pii AS SELECT event_id, province FROM events_clean;
SELECT (SELECT count(*) FROM events_analytics) AS analytics_rows,
       (SELECT count(*) FROM events_pii) AS pii_rows,
       (SELECT count(*) FROM information_schema.columns
         WHERE table_name = 'events_analytics' AND column_name IN ('email', 'province')) AS pii_columns_in_analytics;
-- @task1
SELECT event_id, event_time FROM events_analytics
WHERE event_time < TIMESTAMP '2024-10-01 00:00:00';
-- @task2
SELECT platform,
       count(*) AS total,
       count(*) FILTER (WHERE violation IS NOT NULL) AS bad,
       round(100.0 * count(*) FILTER (WHERE violation IS NOT NULL) / count(*), 1) AS bad_pct
FROM events_checked GROUP BY platform ORDER BY platform;
