with cus as (
    select * from (values
        (1, 'Анна',  '1-123-456-7890'),
        (2, 'Борис', '1-555-010-2233'),
        (3, 'Вера',  '1-800-111-9988')
    ) t(CustomerId, CustomerName, Phone)
)

select
    CustomerId,
    CustomerName,
    {{ phone_number_formatter('cus.Phone') }} as PhoneNumber
from cus
