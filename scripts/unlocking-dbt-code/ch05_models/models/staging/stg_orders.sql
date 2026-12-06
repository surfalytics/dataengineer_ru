{{ config(materialized='view') }}

select
    order_id,
    customer_id,
    -- initcap нет в DuckDB: делаем первую букву заглавной сами
    upper(left(sales_person, 1)) || substr(sales_person, 2) as sales_person,
    cast(order_placed_timestamp as timestamp) as order_placed_timestamp,
    order_status,
    cast(updated_at as timestamp) as updated_at
from {{ ref('raw_orders') }}
