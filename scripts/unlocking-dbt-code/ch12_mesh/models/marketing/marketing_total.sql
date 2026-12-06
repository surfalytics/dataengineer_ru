-- не запускается: модель dbt, её запускает ch12_run.py
select total_revenue from {{ ref('revenue_summary') }}
