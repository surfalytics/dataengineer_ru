SELECT count(*) AS all_rows, count(x) AS non_null, count_if(x IS NULL) AS nulls, avg(x) AS avg_x
FROM (VALUES 10, 20, NULL, 30) AS t(x);
