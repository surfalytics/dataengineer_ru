-- staging: чистим имена и типы сырой таблицы
select
    order_id,
    customer,
    upper(country_code) as country_code,
    cast(amount as decimal(10, 2)) as amount,
    cast(created_at as date) as created_at
from {{ source('shop', 'orders') }}
