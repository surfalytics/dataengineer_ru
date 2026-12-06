{% set statuses = ['placed', 'shipped', 'returned'] %}
select
  cast(OrderPlacedTimestamp as date) OrderPlacedDate,
  {% for i in statuses %}
  count(case when OrderStatus = '{{ i }}' then OrderId end) as NumberOfOrders{{ i | capitalize }}{% if not loop.last %},{% endif %}
  {% endfor %}
from {{ ref('fct_orders') }}
group by 1
