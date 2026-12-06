-- не запускается: модель dbt, её запускает ch12_run.py
select
    order_id::integer as order_id,
    customer_id::integer as customer_id,
    order_date::date as order_date
from {{ source('raw', 'sales_orders') }}
