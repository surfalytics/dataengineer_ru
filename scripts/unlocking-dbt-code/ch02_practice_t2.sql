-- Type 2: штат на день покупки
SELECT c.state, sum(f.amount) AS revenue
FROM fct_sales_line f
JOIN dim_customer c
  ON c.customer_id = f.customer_id
 AND f.sold_at >= c.date_from
 AND (f.sold_at < c.date_to OR c.date_to IS NULL)
GROUP BY c.state
ORDER BY c.state;
