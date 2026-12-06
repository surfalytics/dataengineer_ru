CREATE TABLE fct_sales_order AS
SELECT order_id, sum(amount) AS total_amount, sum(discount_applied) AS total_discount
FROM fct_sales_line
GROUP BY order_id;

SELECT
    (SELECT sum(amount) FROM fct_sales_line)       AS lines_total,
    (SELECT sum(total_amount) FROM fct_sales_order) AS orders_total,
    (SELECT count(*) FROM fct_sales_order)          AS orders;
