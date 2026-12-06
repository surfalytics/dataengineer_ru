CREATE TABLE user_logs AS
SELECT * FROM (VALUES
  (1, 101, TIMESTAMP '2026-03-01 09:00:00', 'login'),
  (1, 101, TIMESTAMP '2026-03-01 09:25:00', 'logout'),
  (1, 102, TIMESTAMP '2026-03-20 18:00:00', 'login'),
  (1, 102, TIMESTAMP '2026-03-20 18:10:00', 'logout'),
  (2, 201, TIMESTAMP '2026-01-05 12:00:00', 'login'),
  (2, 201, TIMESTAMP '2026-01-05 12:40:00', 'logout'),
  (3, 301, TIMESTAMP '2026-03-28 08:00:00', 'login'),
  (3, 301, TIMESTAMP '2026-03-28 09:00:00', 'logout'),
  (4, 401, TIMESTAMP '2026-02-10 20:00:00', 'login'),
  (4, 401, TIMESTAMP '2026-02-10 20:05:00', 'logout')
) AS t(user_id, session_id, event_time, event);

.print --- check
SELECT session_id
FROM user_logs
GROUP BY session_id
HAVING count(*) FILTER (WHERE event = 'login') <> 1
    OR count(*) FILTER (WHERE event = 'logout') <> 1;

.print --- main
WITH sessions AS (
  SELECT user_id, session_id,
         max(event_time) AS ended,
         date_diff('minute', min(event_time), max(event_time)) AS minutes
  FROM user_logs
  GROUP BY user_id, session_id
), users AS (
  SELECT user_id,
         count(*) AS sessions,
         round(avg(minutes), 1) AS avg_minutes,
         max(ended) AS last_active
  FROM sessions
  GROUP BY user_id
)
SELECT user_id, sessions, avg_minutes, last_active,
       last_active < TIMESTAMP '2026-04-01' - INTERVAL 30 DAY AS churned
FROM users
ORDER BY user_id;

.print --- t1
SELECT user_id, count(DISTINCT session_id) AS sessions
FROM user_logs
GROUP BY user_id
HAVING count(DISTINCT session_id) >= 2;

.print --- t2
SELECT session_id, user_id,
       date_diff('minute', min(event_time), max(event_time)) AS minutes
FROM user_logs
GROUP BY session_id, user_id
ORDER BY minutes DESC
LIMIT 1;

.print --- t3
INSERT INTO user_logs VALUES (3, 301, TIMESTAMP '2026-03-28 09:00:00', 'logout');
SELECT user_id, session_id, event_time, event, count(*) AS copies
FROM user_logs
GROUP BY ALL
HAVING count(*) > 1;
