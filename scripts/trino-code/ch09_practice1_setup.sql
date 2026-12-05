CREATE SCHEMA IF NOT EXISTS memory.ch09;
DROP TABLE IF EXISTS memory.ch09.clicks;
CREATE TABLE memory.ch09.clicks AS
SELECT * FROM (VALUES
  (1, 'userid=1&device=mobile&ref=email'),
  (2, 'userid=2&device=desktop'),
  (3, 'userid=3&device=mobile&ref=ads'),
  (4, 'userid=4&ref=email')
) AS t(id, query_string);
