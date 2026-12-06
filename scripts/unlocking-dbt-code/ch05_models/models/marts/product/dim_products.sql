select product_id, product, department
from {{ ref('stg_products') }}
