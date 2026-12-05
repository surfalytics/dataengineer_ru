CREATE SCHEMA IF NOT EXISTS memory.ch08;
DROP TABLE IF EXISTS memory.ch08.page_views;
CREATE TABLE memory.ch08.page_views (user_id bigint, page_url varchar, country varchar);
INSERT INTO memory.ch08.page_views VALUES (2, 'https://a.example/', 'US'), (3, 'https://a.example/x', 'US'), (2, 'https://a.example/', 'DE');
DROP TABLE IF EXISTS memory.ch08.views_copy;
CREATE TABLE memory.ch08.views_copy (
  comment varchar,
  LIKE memory.ch08.page_views INCLUDING PROPERTIES
);
DESCRIBE memory.ch08.views_copy;
DROP TABLE IF EXISTS memory.ch08.views_by_country;
CREATE TABLE memory.ch08.views_by_country AS
SELECT country, count(*) AS views
FROM memory.ch08.page_views
GROUP BY country;
SELECT * FROM memory.ch08.views_by_country ORDER BY country;
DROP TABLE IF EXISTS memory.ch08.views_empty;
CREATE TABLE memory.ch08.views_empty AS
SELECT * FROM memory.ch08.page_views
WITH NO DATA;
SELECT count(*) AS n FROM memory.ch08.views_empty;
