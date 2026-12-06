"""Глава 2: ELT и звёздная схема на DuckDB. Сырые данные грузим как есть, потом превращаем в fact и dimension SQL-ом."""
import duckdb

con = duckdb.connect()

# Extract + Load: сырые продажи кладём в staging без изменений
con.sql("""
CREATE TABLE stg_sales AS
SELECT * FROM (VALUES
  (1, DATE '2026-03-01', 'S1', 'Москва',  'Россия',  'P1', 'Кофе в зёрнах', 'Напитки', 2, 12.50),
  (2, DATE '2026-03-01', 'S2', 'Минск',   'Беларусь','P2', 'Чай зелёный',   'Напитки', 1,  6.00),
  (3, DATE '2026-03-02', 'S1', 'Москва',  'Россия',  'P3', 'Печенье',       'Сладкое', 4,  2.25),
  (4, DATE '2026-03-02', 'S2', 'Минск',   'Беларусь','P1', 'Кофе в зёрнах', 'Напитки', 1, 12.50),
  (5, DATE '2026-03-03', 'S3', 'Алматы',  'Казахстан','P3','Печенье',       'Сладкое', 6,  2.25),
  (6, DATE '2026-03-03', 'S1', 'Москва',  'Россия',  'P2', 'Чай зелёный',   'Напитки', 3,  6.00)
) t(sale_id, sale_date, store_id, city, country, product_id, product_name, category, qty, price)
""")

# Transform: движок хранилища сам строит измерения и таблицу фактов
con.sql("CREATE TABLE dim_store AS SELECT DISTINCT store_id, city, country FROM stg_sales")
con.sql("CREATE TABLE dim_product AS SELECT DISTINCT product_id, product_name, category FROM stg_sales")
con.sql("""
CREATE TABLE fact_sales AS
SELECT sale_id, sale_date, store_id, product_id, qty, price, qty * price AS revenue
FROM stg_sales
""")

print("Выручка по стране и категории (join факта с двумя измерениями):")
con.sql("""
SELECT s.country, p.category, SUM(f.revenue) AS revenue
FROM fact_sales f
JOIN dim_store s   USING (store_id)
JOIN dim_product p USING (product_id)
GROUP BY ALL ORDER BY ALL
""").show()

# Snowflake: категория уходит в отдельную таблицу, в dim_product остаётся только category_id
con.sql("CREATE TABLE dim_category AS SELECT row_number() OVER (ORDER BY category) AS category_id, category FROM (SELECT DISTINCT category FROM dim_product)")
con.sql("""
CREATE TABLE dim_product_sf AS
SELECT p.product_id, p.product_name, c.category_id
FROM dim_product p JOIN dim_category c USING (category)
""")

print("Тот же отчёт в snowflake schema (на один join больше):")
con.sql("""
SELECT s.country, c.category, SUM(f.revenue) AS revenue
FROM fact_sales f
JOIN dim_store s        USING (store_id)
JOIN dim_product_sf p   USING (product_id)
JOIN dim_category c     USING (category_id)
GROUP BY ALL ORDER BY ALL
""").show()
