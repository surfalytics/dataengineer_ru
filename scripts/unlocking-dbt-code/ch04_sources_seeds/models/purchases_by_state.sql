select
    s.state_name,
    count(*) as purchases,
    sum(i.price) as revenue
from {{ source('product', 'purchases') }} as p
inner join {{ source('product', 'items') }} as i
    on p.item_id = i.id
inner join {{ ref('us_states') }} as s
    on p.state_code = s.state_code
group by s.state_name
