{{
  config(
    materialized = 'view' if target.name == 'dev' else 'table'
  )
}}

select * from (values
    (1, timestamp '2024-03-01 09:15:00', 'placed'),
    (2, timestamp '2024-03-01 10:40:00', 'shipped'),
    (3, timestamp '2024-03-01 12:05:00', 'shipped'),
    (4, timestamp '2024-03-01 15:30:00', 'returned'),
    (5, timestamp '2024-03-02 08:00:00', 'placed'),
    (6, timestamp '2024-03-02 11:20:00', 'placed'),
    (7, timestamp '2024-03-02 13:45:00', 'shipped'),
    (8, timestamp '2024-03-02 17:10:00', 'returned'),
    (9, timestamp '2024-03-02 18:00:00', 'placed')
) t(OrderId, OrderPlacedTimestamp, OrderStatus)
