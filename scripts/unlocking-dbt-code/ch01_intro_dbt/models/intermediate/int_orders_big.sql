-- ephemeral: в базе объекта нет, код встроится в другую модель как CTE
select *
from {{ ref('stg_orders') }}
where amount >= 20
