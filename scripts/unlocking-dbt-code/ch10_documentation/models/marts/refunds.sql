-- не запускается: модель dbt, её запускает ch10_run.py
select order_id, amount
from {{ ref('stg_orders') }}
where status = 'refunded'
