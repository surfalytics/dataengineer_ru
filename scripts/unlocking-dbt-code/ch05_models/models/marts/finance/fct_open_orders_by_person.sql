{{ config(materialized='table', tags=['finance']) }}

select o.sales_person, count(*) as open_orders
from {{ ref('int_open_orders') }} as o
group by 1
