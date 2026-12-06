{{ config(materialized='incremental', unique_key='order_id') }}

-- incremental: после первого запуска берём только новые заказы
select order_id, country_code, amount, created_at
from {{ ref('stg_orders') }}
{% if is_incremental() %}
where order_id > (select max(order_id) from {{ this }})
{% endif %}
