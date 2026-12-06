{{
    config(
        materialized = 'incremental',
        unique_key = 'order_id',
        incremental_strategy = 'delete+insert',
        tags = ['finance']
    )
}}

with get_orders_revenue as (
    select order_id, sum(price) as revenue
    from {{ ref('int_orders_items_products_joined') }}
    group by 1
)

select
    ord.order_id,
    ord.order_placed_timestamp,
    ord.updated_at,
    ord.order_status,
    ord.sales_person,
    rev.revenue
from get_orders_revenue as rev
join {{ ref('stg_orders') }} as ord
    on rev.order_id = ord.order_id
{% if is_incremental() %}
where ord.updated_at > (select max(updated_at) from {{ this }})
{% endif %}
