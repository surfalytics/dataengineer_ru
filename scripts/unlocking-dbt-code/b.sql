select 'not_negative(price)' as test, count(*) as bad_rows
from sales where price < 0
union all
select 'accepted_values(status)', count(*)
from sales where status not in ('placed', 'shipped', 'completed', 'returned')
union all
select 'relationships(customer_id)', count(*)
from sales s
left join customers c using (customer_id)
where c.customer_id is null
union all
select 'unique(sales_id)', count(*)
from (select sales_id from sales group by sales_id having count(*) > 1);
