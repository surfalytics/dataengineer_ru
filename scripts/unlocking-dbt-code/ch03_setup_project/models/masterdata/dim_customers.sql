select
    customers.customer_id,
    customers.customer_name,
    customers.email,
    customers.city
from {{ ref('stg_crm_customers') }} as customers
