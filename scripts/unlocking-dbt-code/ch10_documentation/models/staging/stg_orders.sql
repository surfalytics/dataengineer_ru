-- не запускается: модель dbt, её запускает ch10_run.py
select
    order_id,
    product,
    status,
    amount,
    cast(ordered_at as date) as order_date
from {{ source('product_db', 'orders') }}
