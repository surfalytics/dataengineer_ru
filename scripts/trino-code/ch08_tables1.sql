CREATE SCHEMA IF NOT EXISTS memory.ch08;
DROP TABLE IF EXISTS memory.ch08.page_views;
CREATE TABLE memory.ch08.page_views (
  view_time timestamp,
  user_id bigint,
  page_url varchar,
  country varchar
);
INSERT INTO memory.ch08.page_views VALUES
  (TIMESTAMP '2026-01-26 20:40:15', 2, 'https://a.example/', 'US'),
  (TIMESTAMP '2026-01-26 20:41:01', 3, 'https://a.example/x', 'US'),
  (TIMESTAMP '2026-01-27 09:00:00', 2, 'https://a.example/', 'DE');
SELECT count(*) AS n FROM memory.ch08.page_views;
SHOW CREATE TABLE memory.ch08.page_views;
