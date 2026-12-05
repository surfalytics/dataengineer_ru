SELECT orderstatus, count(*) AS orders, cast(round(avg(totalprice)) AS integer) AS average_price
FROM tpch.tiny.orders
GROUP BY orderstatus
ORDER BY orderstatus;
