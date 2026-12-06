-- grain: одна позиция в чеке
select
    s.item_id                                      as sales_line_id,
    c.customer_key,
    md5(s.product_id::varchar)                     as product_key,
    strftime(s.sold_at, '%Y%m%d')::int             as date_key,
    s.order_id,
    s.item_id,
    s.amount,
    s.discount                                     as discount_applied,
    s.tax                                          as tax_amount,
    s.cost                                         as company_cost,
    s.amount - s.discount - s.cost                 as profit_loss,
    (s.used_coupon = 'Y')::int                     as used_coupon,
    (s.paid_cash = 'Y')::int                       as paid_cash
from {{ ref('stg_sale_items') }} s
join {{ ref('dim_customer') }} c
  on  c.customer_id = s.customer_id
  and s.sold_at >= c.date_from
  and (s.sold_at < c.date_to or c.date_to is null)
