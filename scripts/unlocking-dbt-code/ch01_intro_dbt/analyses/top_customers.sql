-- analyses: dbt компилирует файл, но не запускает
select customer, sum(amount) as total
from {{ ref('stg_orders') }}
group by customer
order by total desc
