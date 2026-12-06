{{ config(materialized='ephemeral') }}

select order_id, sales_person
from {{ ref('stg_orders') }}
where order_status = 'placed'
