-- Postgres, база ch10
SET client_min_messages = warning;
CREATE EXTENSION IF NOT EXISTS vector;
DROP TABLE IF EXISTS toy;
CREATE TABLE toy (id int PRIMARY KEY, review text, v vector(3));
INSERT INTO toy VALUES
  (1, 'Оператор был вежлив и всё объяснил', '[0.9,0.1,0.0]'),
  (2, 'Поддержка быстро вернула деньги',    '[0.8,0.3,0.1]'),
  (3, 'Курьер опоздал на три дня',           '[0.1,0.9,0.1]'),
  (4, 'Посылка пришла вовремя',              '[0.0,0.8,0.2]'),
  (5, 'Куртка тёплая и сидит хорошо',        '[0.0,0.1,0.9]'),
  (6, 'Экран пришёл разбитым',               '[0.1,0.4,0.8]');
SELECT id, review,
       round((v <=> '[1,0,0]')::numeric, 3) AS cosine,
       round((v <-> '[1,0,0]')::numeric, 3) AS euclid,
       round(((v <#> '[1,0,0]') * -1)::numeric, 3) AS dot
FROM toy ORDER BY cosine, id;
