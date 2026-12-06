-- не запускается: модель dbt, её запускает ch12_run.py
select
    sum(revenue) as total_revenue,
    count(*) as days
from {{ ref('revenue_by_day') }}
