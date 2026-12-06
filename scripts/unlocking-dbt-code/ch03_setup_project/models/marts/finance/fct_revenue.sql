select
    customers.customer_id,
    customers.customer_name,
    sum(orders.amount) as revenue
from {{ ref('int_finance_orders_paid') }} as orders
join {{ ref('dim_customers') }} as customers using (email)
group by 1, 2
