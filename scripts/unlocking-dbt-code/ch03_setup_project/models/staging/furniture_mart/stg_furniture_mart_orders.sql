select
    id as order_id,
    lower(customer_email) as email,
    item,
    amount,
    status
from {{ source('furniture_mart', 'orders') }}
