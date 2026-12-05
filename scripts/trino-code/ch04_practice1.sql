-- Шаг: сколько строк даст наивный план из примера 4-1 (CrossJoin трёх таблиц)
SELECT
    (SELECT count(*) FROM tpch.tiny.nation) AS n_rows,
    (SELECT count(*) FROM tpch.tiny.orders) AS o_rows,
    (SELECT count(*) FROM tpch.tiny.customer) AS c_rows,
    (SELECT count(*) FROM tpch.tiny.nation) *
    (SELECT count(*) FROM tpch.tiny.orders) *
    (SELECT count(*) FROM tpch.tiny.customer) AS naive_rows;
