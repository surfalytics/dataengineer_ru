select s.order_id, s.customer_id, c.phone, s.placed_at
from {{ source('shop', 'sales') }} as s
left join {{ ref('customers_ts') }} as c
  on s.customer_id = c.customer_id
 and s.placed_at >= c.dbt_valid_from
 and s.placed_at < coalesce(c.dbt_valid_to, timestamp '2099-12-31')
