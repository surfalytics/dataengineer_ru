SELECT count(*) AS n FROM tpch.tiny.orders WHERE orderdate > CAST('1998-01-01' AS DATE);
SELECT cast('1' AS integer) AS ok;
SELECT try_cast('a' AS integer) AS bad;
