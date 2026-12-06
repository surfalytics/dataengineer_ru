select s.sales_id, s.customer_id
from sales s
left join customers c using (customer_id)
where s.status = 'placed' and c.customer_id is null;
