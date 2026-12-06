-- не запускается: модель dbt, её запускает ch12_run.py
select
    order_id::integer as order_id,
    customer_id::integer as customer_id,
    amount::decimal(10,2) as amount,
    order_date::date as purchased_at,
    channel::varchar as source_channel
from {{ source('raw', 'sales_orders') }}
