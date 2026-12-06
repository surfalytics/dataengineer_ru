-- Практика к главе 14: метаданные табличного формата как обычные таблицы
CREATE TABLE data_files AS
SELECT * FROM (VALUES
  ('f1', 'Action',      40,    5.0,   180.0, 1, 3),
  ('f2', 'Action',      35,   20.0,   950.0, 1, 3),
  ('f3', 'Documentary', 20,    8.0,   240.0, 1, 2),
  ('f4', 'Documentary', 25,   15.0,   410.0, 1, 2),
  ('f5', 'Comedy',      30,    4.0,  1320.0, 1, 3),
  ('f6', 'Comedy',      30,   12.0,   600.0, 1, 3),
  ('f7', 'Action',      75,    5.0,   950.0, 3, NULL),
  ('f8', 'Comedy',      60,    4.0,  1320.0, 3, NULL)
) t(file_id, category, row_count, min_amount, max_amount, added_in, removed_in);

CREATE MACRO visible(s) AS TABLE
SELECT * FROM data_files
WHERE added_in <= s AND (removed_in IS NULL OR removed_in > s);

SELECT 1 AS snapshot, count(*) AS files, sum(row_count) AS row_count FROM visible(1)
UNION ALL SELECT 2, count(*), sum(row_count) FROM visible(2)
UNION ALL SELECT 3, count(*), sum(row_count) FROM visible(3);

SELECT category, sum(row_count) AS row_count FROM visible(1)
WHERE category = 'Documentary' GROUP BY category;

SELECT count(*) AS files_to_scan, (SELECT count(*) FROM visible(3)) AS files_total
FROM visible(3) WHERE max_amount > 1000;

WITH snaps AS (
  SELECT s AS snapshot_id, 40 - (s - 1) // 3 AS age_days
  FROM generate_series(1, 120) t(s)
), ranked AS (
  SELECT *, row_number() OVER (ORDER BY snapshot_id DESC) AS rn FROM snaps
)
SELECT count(*) AS kept, max(age_days) AS oldest_kept_age_days
FROM ranked WHERE age_days <= 31 OR rn <= 100;
