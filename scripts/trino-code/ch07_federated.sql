CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.order_status;
CREATE TABLE memory.ch07.order_status AS
SELECT * FROM (VALUES
    ('F', 'Выполнен'),
    ('O', 'Открыт'),
    ('P', 'В обработке')
) AS t (code, description);

SELECT o.orderstatus, s.description, count(*) AS orders
FROM tpch.tiny.orders AS o, memory.ch07.order_status AS s
WHERE s.code = o.orderstatus
GROUP BY o.orderstatus, s.description
ORDER BY orders DESC;
