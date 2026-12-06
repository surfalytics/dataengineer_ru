-- не запускается: модель dbt, её запускает ch12_run.py
select
    purchased_at,
    sum(amount) as revenue
from {{ ref('orders', v=2) }}
group by purchased_at
