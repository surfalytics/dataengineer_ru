SELECT (SELECT count(*) FROM tpch.tiny.customer) AS customers,
       (SELECT count(*) FROM tpch.tiny.orders) AS orders,
       (SELECT count(*) FROM tpch.tiny.nation) AS nations;
