-- grain: один заказ. Агрегат над fct_sales_line
select
    order_id,
    sum(amount)           as total_amount,
    sum(discount_applied) as total_discount,
    sum(tax_amount)       as total_tax,
    sum(profit_loss)      as total_profit
from {{ ref('fct_sales_line') }}
group by order_id
