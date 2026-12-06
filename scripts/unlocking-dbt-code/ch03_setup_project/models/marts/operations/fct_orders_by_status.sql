select
    status,
    count(*) as orders_count
from {{ ref('stg_furniture_mart_orders') }}
group by 1
