select order_items_id, order_id, product_id
from {{ ref('raw_orderitems') }}
