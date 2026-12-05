DESCRIBE tpch.tiny.orders;
SELECT (SELECT count(*) FROM tpch.tiny.customer) AS customers,
       (SELECT count(*) FROM tpch.tiny.orders) AS orders;
