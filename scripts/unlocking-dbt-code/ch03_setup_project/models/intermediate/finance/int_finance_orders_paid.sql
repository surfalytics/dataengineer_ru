select
    order_id,
    email,
    amount
from {{ ref('stg_furniture_mart_orders') }}
where status = 'paid'
