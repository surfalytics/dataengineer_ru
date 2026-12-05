PREPARE big_orders FROM
SELECT orderpriority, count(*) AS orders
FROM tpch.tiny.orders
WHERE orderstatus = ? AND totalprice > ?
GROUP BY orderpriority
ORDER BY orderpriority;

EXECUTE big_orders USING 'F', 300000;

EXECUTE big_orders USING 'O', 300000;

DESCRIBE INPUT big_orders;

DEALLOCATE PREPARE big_orders;
