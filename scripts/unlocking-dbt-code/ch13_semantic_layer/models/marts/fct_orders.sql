-- Факты: один заказ в строке. Грейн: order_id
select
    order_id,
    customer_id,
    order_status,
    cast(ordered_at as date) as ordered_at,
    gross_value,
    discount_value
from (values
    (1,  1, 'completed', '2024-01-05 10:00:00', 100, 10),
    (2,  1, 'completed', '2024-02-11 12:30:00', 150, 0),
    (3,  2, 'cancelled', '2024-01-20 09:15:00', 80,  8),
    (4,  2, 'cancelled', '2024-02-02 16:40:00', 60,  0),
    (5,  3, 'completed', '2024-02-15 11:00:00', 200, 20),
    (6,  3, 'cancelled', '2024-03-03 14:20:00', 90,  0),
    (7,  4, 'completed', '2024-03-07 08:50:00', 120, 12),
    (8,  4, 'cancelled', '2024-03-18 19:05:00', 70,  0),
    (9,  5, 'completed', '2024-03-25 13:35:00', 300, 30),
    (10, 5, 'completed', '2024-04-02 10:10:00', 50,  0),
    (11, 6, 'cancelled', '2024-04-09 17:45:00', 110, 0),
    (12, 6, 'placed',   '2024-04-15 15:25:00', 95,  5)
) t(order_id, customer_id, order_status, ordered_at, gross_value, discount_value)
