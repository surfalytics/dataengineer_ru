SELECT a, b, count(*) AS n
FROM (VALUES ('x', 1), ('x', 2), ('y', 1)) AS t(a, b)
GROUP BY CUBE (a, b)
ORDER BY a, b;
