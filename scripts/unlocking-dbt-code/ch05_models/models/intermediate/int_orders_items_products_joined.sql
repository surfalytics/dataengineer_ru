{{ config(materialized='table') }}

select
    itm.order_items_id,
    itm.order_id,
    pro.product,
    pro.department,
    pro.price
from {{ ref('stg_orderitems') }} as itm
join {{ ref('stg_products') }} as pro
    on itm.product_id = pro.product_id
