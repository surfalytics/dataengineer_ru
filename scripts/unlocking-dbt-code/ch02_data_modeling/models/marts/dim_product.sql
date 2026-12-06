-- Измерение denormalized: категория и бренд лежат прямо в строке товара
select
    md5(product_id::varchar)  as product_key,
    product_id,
    product_name,
    category,
    brand
from {{ ref('stg_products') }}
