with checks as (
    select 'not_negative(price)' as test, count(*) as bad_rows
    from sales where price < 0
    union all
    select 'accepted_values(status)', count(*)
    from sales where status not in ('placed', 'shipped', 'completed', 'returned')
    union all
    select 'relationships(customer_id)', count(*)
    from sales s left join customers c using (customer_id)
    where c.customer_id is null
)
select test, bad_rows,
       case when bad_rows > 5 then 'error'
            when bad_rows > 0 then 'warn'
            else 'pass' end as verdict
from checks;
