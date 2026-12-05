-- Оценка CBO: строки до фильтра * (1 - доля NULL) / число уникальных значений
SELECT
    count(*) AS unfiltered_rows,
    count(DISTINCT partkey) AS distinct_partkeys,
    round(count(*) * 1.0 / count(DISTINCT partkey), 4) AS estimate,
    (SELECT count(*) FROM tpch.tiny.lineitem WHERE partkey = 200) AS real_rows
FROM tpch.tiny.lineitem;
