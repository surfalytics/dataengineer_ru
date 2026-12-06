-- Star: один join
SELECT p.category, sum(f.amount) AS revenue
FROM fct_sales_line f
JOIN dim_product p USING (product_key)
GROUP BY p.category
ORDER BY p.category;
