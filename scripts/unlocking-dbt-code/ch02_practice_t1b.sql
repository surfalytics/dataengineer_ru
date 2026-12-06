-- Snowflake: три join вместо одного
SELECT c.category, sum(f.amount) AS revenue
FROM fct_sales_line f
JOIN sf_product p USING (product_key)
JOIN sf_category c USING (category_key)
GROUP BY c.category
ORDER BY c.category;
