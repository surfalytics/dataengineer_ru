select product_id, product, department, price
from {{ ref('raw_products') }}
