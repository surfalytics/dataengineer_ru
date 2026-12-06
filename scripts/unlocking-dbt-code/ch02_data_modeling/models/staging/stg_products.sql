select
    product_id,
    product_name,
    category,
    brand
from {{ source('shop', 'products') }}
