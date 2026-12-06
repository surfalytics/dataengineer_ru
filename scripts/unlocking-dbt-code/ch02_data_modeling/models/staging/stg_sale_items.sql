select
    item_id,
    order_id,
    customer_id,
    product_id,
    sold_at,
    amount,
    discount,
    tax,
    cost,
    used_coupon,
    paid_cash
from {{ source('shop', 'sale_items') }}
