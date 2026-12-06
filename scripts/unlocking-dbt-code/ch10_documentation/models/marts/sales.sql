-- не запускается: модель dbt, её запускает ch10_run.py
{{ config(meta={"contact": "Борис"}) }}

select
    product,
    order_date as sales_date,
    sum(amount) as sales_total
from {{ ref('stg_orders') }}
where status = 'completed'
group by product, order_date
