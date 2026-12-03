# Точные числа: DOUBLE неточен, DECIMAL(5, 2) точен, но с пределом
import duckdb

con = duckdb.connect()

as_double, as_decimal = con.sql(
    "SELECT 0.1::DOUBLE + 0.2::DOUBLE, 0.1::DECIMAL(5, 2) + 0.2::DECIMAL(5, 2)"
).fetchone()
print("0.1 + 0.2, DOUBLE: ", as_double)
print("0.1 + 0.2, DECIMAL:", as_decimal)

# DECIMAL(5, 2): всего 5 цифр, 2 из них после точки, максимум 999.99
con.execute("CREATE TABLE fares (amount DECIMAL(5, 2))")
con.execute("INSERT INTO fares VALUES (999.99)")
try:
    con.execute("INSERT INTO fares VALUES (1000.00)")
except duckdb.Error as e:
    print("Ошибка:", str(e).splitlines()[0])
