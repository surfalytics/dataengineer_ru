"""Глава 15: additive и non-additive меры. Count distinct и median нельзя складывать по группам."""
import duckdb

con = duckdb.connect()

# посетители по месяцам: один человек может прийти в несколько месяцев
con.sql("""
CREATE TABLE visits AS
SELECT * FROM (VALUES
    ('2024-01', 'ann'), ('2024-01', 'bob'), ('2024-01', 'cat'),
    ('2024-02', 'ann'), ('2024-02', 'bob'), ('2024-02', 'dan'),
    ('2024-03', 'ann'), ('2024-03', 'eve')
) t(month, customer)
""")
monthly = con.sql("SELECT month, count(DISTINCT customer) FROM visits GROUP BY month ORDER BY month").fetchall()
total = con.sql("SELECT count(DISTINCT customer) FROM visits").fetchone()[0]
print("уникальных по месяцам:", [n for _, n in monthly])
print("сумма по месяцам:", sum(n for _, n in monthly))
print("уникальных за квартал:", total)

# суммы заказов в двух магазинах
con.sql("""
CREATE TABLE orders AS
SELECT * FROM (VALUES
    ('A', 10), ('A', 20), ('A', 90),
    ('B', 30), ('B', 40), ('B', 50), ('B', 60)
) t(shop, amount)
""")
medians = con.sql("SELECT shop, median(amount) FROM orders GROUP BY shop ORDER BY shop").fetchall()
overall = con.sql("SELECT median(amount) FROM orders").fetchone()[0]
print("медианы магазинов:", [m for _, m in medians])
print("среднее медиан:", sum(m for _, m in medians) / len(medians))
print("медиана по всем заказам:", overall)
