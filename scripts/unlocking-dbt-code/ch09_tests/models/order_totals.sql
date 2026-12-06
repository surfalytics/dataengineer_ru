select
    order_id,
    sum(price) as revenue,
    case
        when sum(price) >= 70 then 'large'
        when sum(price) >= 30 then 'medium'
        else 'small'
    end as size_band
from {{ ref('stg_sales') }}
group by order_id
