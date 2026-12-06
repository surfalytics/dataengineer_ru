select
    sales_id,
    order_id,
    status,
    cast(price as decimal(10, 2)) as price,
    customer_id
from {{ ref('sales') }}
