-- table: пересоздаётся при каждом запуске
select
    c.country_name,
    count(*) as big_orders,
    sum(o.amount) as revenue
from {{ ref('int_orders_big') }} as o
join {{ ref('country_codes') }} as c using (country_code)
group by c.country_name
