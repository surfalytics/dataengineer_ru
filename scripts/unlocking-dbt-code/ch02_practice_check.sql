SELECT
    (SELECT count(*) - count(DISTINCT sales_line_id) FROM fct_sales_line)                  AS duplicate_lines,
    (SELECT count(*) FROM fct_sales_line f
       LEFT JOIN dim_product p USING (product_key) WHERE p.product_key IS NULL)            AS orphan_products;
