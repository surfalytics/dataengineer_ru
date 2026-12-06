select
  cast(OrderPlacedTimestamp as date) OrderPlacedDate,
  count(case when OrderStatus = 'placed' then OrderId end) as NumberOfOrdersPlaced,
  count(case when OrderStatus = 'shipped' then OrderId end) as NumberOfOrdersShipped,
  count(case when OrderStatus = 'returned' then OrderId end) as NumberOfOrdersReturned
from {{ ref('fct_orders') }}
group by 1
