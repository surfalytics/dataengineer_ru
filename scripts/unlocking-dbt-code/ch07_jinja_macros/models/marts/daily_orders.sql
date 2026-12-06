select
  cast(OrderPlacedTimestamp as date) OrderPlacedDate,
  {% for i in get_order_statuses() %}
  count(case when OrderStatus = '{{ i }}' then OrderId end) as NumberOfOrders{{ i | capitalize }}{% if not loop.last %},{% endif %}
  {% endfor %}
from {{ ref('fct_orders') }}
group by 1
