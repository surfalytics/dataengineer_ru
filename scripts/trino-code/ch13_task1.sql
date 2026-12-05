SELECT company,
       round(CAST(queries_per_day AS double) / users, 1) AS queries_per_user
FROM memory.ch13.deployments
WHERE users IS NOT NULL AND queries_per_day IS NOT NULL
ORDER BY queries_per_user DESC;
