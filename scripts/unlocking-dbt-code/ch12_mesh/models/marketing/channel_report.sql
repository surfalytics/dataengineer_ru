-- не запускается: модель dbt, её запускает ch12_run.py
select
    source_channel,
    count(*) as orders
from {{ ref('orders') }}
group by source_channel
