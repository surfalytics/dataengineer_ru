-- Измерение Type 2: одна строка на версию клиента
select
    md5(customer_id::varchar || '|' || valid_from::varchar)        as customer_key,
    customer_id,
    first_name || ' ' || last_name                                 as customer_name,
    state,
    case when is_loyal = 1 then 'Да' else 'Нет' end                as loyalty_member,
    valid_from                                                     as date_from,
    lead(valid_from) over (partition by customer_id order by valid_from) as date_to,
    md5(concat_ws('|', first_name, last_name, state, is_loyal))    as row_hash
from {{ ref('stg_customer_versions') }}
