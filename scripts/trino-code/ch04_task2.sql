-- Сколько строк даст неудачный порядок соединения, а сколько удачный
SELECT
    (SELECT count(*) FROM tpch.tiny.nation) * (SELECT count(*) FROM tpch.tiny.orders) AS cross_nation_orders,
    (SELECT count(*) FROM tpch.tiny.customer c JOIN tpch.tiny.nation n ON c.nationkey = n.nationkey) AS join_customer_nation;
