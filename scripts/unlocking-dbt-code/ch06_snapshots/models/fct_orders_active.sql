select s.order_id, s.customer_id, c.phone, s.placed_at
from {{ source('shop', 'sales') }} as s
left join {{ ref('customers_ts') }} as c
  on s.customer_id = c.customer_id
where c.dbt_valid_to is null
