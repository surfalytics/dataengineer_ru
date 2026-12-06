-- Измерение клиентов Type 2: одна строка на версию
CREATE TABLE dim_customer AS
SELECT * FROM (VALUES
    (1, 1, 'Анна',  'CA', DATE '2025-01-01', DATE '2025-03-01'),
    (2, 1, 'Анна',  'NY', DATE '2025-03-01', NULL),
    (3, 2, 'Борис', 'TX', DATE '2025-01-01', NULL)
) t(customer_key, customer_id, customer_name, state, date_from, date_to);

-- Star schema: категория и бренд лежат прямо в измерении
CREATE TABLE dim_product AS
SELECT * FROM (VALUES
    (10, 'Кофе',  'Бакалея', 'Бодрое утро'),
    (20, 'Чай',   'Бакалея', 'Бодрое утро'),
    (30, 'Кружка','Посуда',  'Домашний уют')
) t(product_key, product_name, category, brand);

-- Snowflake: те же данные, разбитые на три таблицы
CREATE TABLE sf_category AS SELECT DISTINCT dense_rank() OVER (ORDER BY category) AS category_key, category FROM dim_product;
CREATE TABLE sf_brand    AS SELECT DISTINCT dense_rank() OVER (ORDER BY brand) AS brand_key, brand FROM dim_product;
CREATE TABLE sf_product AS
SELECT p.product_key, p.product_name, c.category_key, b.brand_key
FROM dim_product p
JOIN sf_category c USING (category)
JOIN sf_brand b USING (brand);

-- grain: одна позиция в чеке
CREATE TABLE fct_sales_line AS
SELECT * FROM (VALUES
    (1, 100, 1, 10, DATE '2025-02-10', 20.0, 0.0),
    (2, 100, 1, 30, DATE '2025-02-10', 12.0, 2.0),
    (3, 101, 2, 20, DATE '2025-04-05', 10.0, 0.0),
    (4, 102, 2, 10, DATE '2025-02-20', 20.0, 0.0)
) t(sales_line_id, order_id, customer_id, product_key, sold_at, amount, discount_applied);
