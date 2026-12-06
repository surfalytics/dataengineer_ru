select
    customer_id,
    first_name,
    last_name,
    state,
    is_loyal,
    valid_from
from {{ source('shop', 'customer_versions') }}
