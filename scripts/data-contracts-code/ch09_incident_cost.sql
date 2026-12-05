-- @setup
-- Работа над инцидентами с данными: кто и сколько часов потратил (учебные цифры)
CREATE TABLE incident_work AS
SELECT * FROM (VALUES
  (1, 'до',    'high',   'data analyst',  6),
  (1, 'до',    'high',   'data engineer', 10),
  (1, 'до',    'high',   'software engineer', 8),
  (2, 'до',    'low',    'data analyst',  3),
  (2, 'до',    'low',    'data engineer', 4),
  (3, 'до',    'high',   'data analyst',  5),
  (3, 'до',    'high',   'data engineer', 12),
  (3, 'до',    'high',   'software engineer', 10),
  (4, 'до',    'medium', 'data analyst',  4),
  (4, 'до',    'medium', 'data engineer', 6),
  (4, 'до',    'medium', 'software engineer', 3),
  (5, 'до',    'low',    'data analyst',  2),
  (5, 'до',    'low',    'data engineer', 3),
  (6, 'до',    'medium', 'data analyst',  4),
  (6, 'до',    'medium', 'data engineer', 7),
  (6, 'до',    'medium', 'software engineer', 5),
  (7, 'после', 'low',    'data analyst',  2),
  (7, 'после', 'low',    'data engineer', 2),
  (8, 'после', 'medium', 'data analyst',  3),
  (8, 'после', 'medium', 'data engineer', 5),
  (8, 'после', 'medium', 'software engineer', 2)
) t(incident_id, period, severity, role, hours);
-- Ставка в час: условные цифры. Реальные зарплаты берите из открытых данных или у руководства
CREATE TABLE rates AS
SELECT * FROM (VALUES
  ('data analyst', 50), ('data engineer', 70), ('software engineer', 80)
) t(role, usd_per_hour);
-- @cost
SELECT w.role,
       sum(w.hours)                  AS hours,
       sum(w.hours * r.usd_per_hour) AS cost_usd
FROM incident_work w JOIN rates r USING (role)
WHERE w.period = 'до'
GROUP BY w.role
ORDER BY cost_usd DESC;
-- @compare
-- Оба периода длятся по 4 недели
SELECT w.period,
       count(DISTINCT w.incident_id)                          AS incidents,
       round(count(DISTINCT w.incident_id) / 4.0, 2)          AS incidents_per_week,
       sum(w.hours) FILTER (WHERE w.role = 'software engineer') AS swe_hours,
       sum(w.hours * r.usd_per_hour)                          AS cost_usd
FROM incident_work w JOIN rates r USING (role)
GROUP BY w.period
ORDER BY w.period DESC;
-- @task1
SELECT w.severity,
       count(DISTINCT w.incident_id) AS incidents,
       sum(w.hours * r.usd_per_hour) AS cost_usd
FROM incident_work w JOIN rates r USING (role)
WHERE w.period = 'до'
GROUP BY w.severity
ORDER BY cost_usd DESC;
-- @task2
SELECT period,
       round(sum(hours) FILTER (WHERE role = 'software engineer')::DOUBLE
             / count(DISTINCT incident_id), 1) AS swe_hours_per_incident
FROM incident_work
GROUP BY period
ORDER BY period DESC;
