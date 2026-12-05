-- Distributed join: ключи делим по joinkey mod 3 между тремя worker
WITH keys(side, k) AS (
    VALUES ('probe', 4), ('probe', 5), ('probe', 6), ('probe', 7), ('probe', 9),
           ('probe', 10), ('probe', 11), ('probe', 14),
           ('build', 4), ('build', 6), ('build', 9), ('build', 10), ('build', 17))
SELECT
    k % 3 + 1 AS worker,
    array_join(array_agg(k ORDER BY k) FILTER (WHERE side = 'probe'), ',') AS probe,
    array_join(array_agg(k ORDER BY k) FILTER (WHERE side = 'build'), ',') AS build
FROM keys
GROUP BY k % 3
ORDER BY worker;
