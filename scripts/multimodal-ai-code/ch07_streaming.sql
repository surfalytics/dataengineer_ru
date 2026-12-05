-- Глава 7: event time против времени прихода, fallback, опоздавшие записи, drift. Запуск: duckdb -bail :memory: < ch07_streaming.sql
CREATE TABLE frames AS SELECT * FROM (VALUES
  ('t1', 'P1', TIMESTAMP '2025-04-30 16:00:46.100', TIMESTAMP '2025-04-30 16:00:46.300'),
  ('t2', 'P1', TIMESTAMP '2025-04-30 16:00:46.600', TIMESTAMP '2025-04-30 16:00:46.700'),
  ('t3', 'P1', TIMESTAMP '2025-04-30 16:00:47.100', TIMESTAMP '2025-04-30 16:00:47.200'),
  ('t4', 'P1', TIMESTAMP '2025-04-30 16:00:47.600', TIMESTAMP '2025-04-30 16:00:47.800'),
  ('t5', 'P3', TIMESTAMP '2025-04-30 16:00:47.100', TIMESTAMP '2025-04-30 16:00:47.150')
) t(frame_id, plot_id, event_ts, arrival_ts);
CREATE TABLE soil AS SELECT * FROM (VALUES
  ('s1', 'P1', TIMESTAMP '2025-04-30 16:00:46.000', TIMESTAMP '2025-04-30 16:00:46.050', 0.41),
  ('s2', 'P1', TIMESTAMP '2025-04-30 16:00:47.000', TIMESTAMP '2025-04-30 16:00:47.700', 0.55),
  ('s3', 'P1', TIMESTAMP '2025-04-30 16:00:48.000', TIMESTAMP '2025-04-30 16:00:49.300', 0.58)
) t(soil_id, plot_id, event_ts, arrival_ts, vwc);
SELECT (SELECT count(*) FROM frames) AS frames, (SELECT count(*) FROM soil) AS soil_readings;
-- Опоздавшие: от события до прихода больше 800 мс. Идут в quarantine, в join не попадают.
SELECT soil_id, date_diff('millisecond', event_ts, arrival_ts) AS delay_ms,
       delay_ms > 800 AS late
FROM soil ORDER BY soil_id;
-- Сравнение: пара по времени прихода и пара по event time
SELECT f.frame_id, a.soil_id AS by_arrival, e.soil_id AS by_event_time,
       date_diff('millisecond', e.event_ts, f.event_ts) AS gap_ms
FROM frames f
ASOF LEFT JOIN (SELECT * FROM soil) a ON f.plot_id = a.plot_id AND f.arrival_ts >= a.arrival_ts
ASOF LEFT JOIN (SELECT * FROM soil WHERE date_diff('millisecond', event_ts, arrival_ts) <= 800) e
  ON f.plot_id = e.plot_id AND f.event_ts >= e.event_ts
WHERE f.plot_id = 'P1'
ORDER BY f.frame_id;
-- Fusion с fallback: если замер старше 500 мс или его нет, кадр идёт в vision-only
CREATE VIEW fusion AS
SELECT f.frame_id, f.plot_id, e.soil_id, e.vwc,
       date_diff('millisecond', e.event_ts, f.event_ts) AS gap_ms,
       CASE WHEN e.soil_id IS NOT NULL AND date_diff('millisecond', e.event_ts, f.event_ts) <= 500
            THEN 'fused' ELSE 'vision_only' END AS path
FROM frames f
ASOF LEFT JOIN (SELECT * FROM soil WHERE date_diff('millisecond', event_ts, arrival_ts) <= 800) e
  ON f.plot_id = e.plot_id AND f.event_ts >= e.event_ts;
SELECT frame_id, path, gap_ms FROM fusion ORDER BY frame_id;
SELECT path, count(*) AS frames, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
FROM fusion GROUP BY path ORDER BY path;
-- Drift: данные недель 1 и 2 (генерируем сами, без случайности)
CREATE TABLE vwc_log AS
SELECT i, period, vwc,
       0.2 + 0.9 * vwc + ((hash(i + 3) % 2001)::BIGINT - 1000) / 20000.0
         + CASE WHEN period = 'week2' THEN ((hash(i + 7) % 2001)::BIGINT - 1000) / 1500.0 ELSE 0 END AS ndvi
FROM (
  SELECT i, CASE WHEN i < 1000 THEN 'baseline' WHEN i < 1500 THEN 'week1' ELSE 'week2' END AS period,
         CASE WHEN i < 1500 THEN 0.42 ELSE 0.71 END + ((hash(i) % 2001)::BIGINT - 1000) / 10000.0 AS vwc
  FROM generate_series(0, 1999) t(i)
);
WITH b AS (SELECT avg(vwc) AS mu, stddev(vwc) AS sd FROM vwc_log WHERE period = 'baseline')
SELECT l.period, round(avg(l.vwc), 2) AS mean_vwc,
       round((avg(l.vwc) - b.mu) / b.sd, 1) AS z,
       CASE WHEN abs((avg(l.vwc) - b.mu) / b.sd) > 2 THEN 'ТРЕВОГА' ELSE 'ок' END AS status
FROM vwc_log l, b GROUP BY l.period, b.mu, b.sd ORDER BY l.period;
SELECT period, round(corr(vwc, ndvi), 2) AS r_vwc_ndvi FROM vwc_log GROUP BY period ORDER BY period;
