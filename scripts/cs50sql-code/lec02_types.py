# Типы данных: как хранить деньги, и как DuckDB проверяет типы
import duckdb

con = duckdb.connect()

# Три способа хранить плату за проезд: 1000 поездок по 0.10
total = 0.0
for _ in range(1000):
    total += 0.1                       # обычный float: 1000 раз по 0.10
print("float в Python:", total)
print("0.1 + 0.2 как DOUBLE:", con.execute("SELECT 0.1::DOUBLE + 0.2::DOUBLE").fetchone()[0])
print("DECIMAL(10,2):", con.execute("SELECT sum(0.10::DECIMAL(10,2)) FROM range(1000)").fetchone()[0])
print("центы, INTEGER:", con.execute("SELECT sum(10) FROM range(1000)").fetchone()[0])

# Целые числа: размер выбираем мы
print(con.execute("SELECT typeof(1::TINYINT), typeof(1::SMALLINT), typeof(1::INTEGER), typeof(1::BIGINT)").fetchone())
try:
    con.execute("SELECT 200::TINYINT")                    # TINYINT: от -128 до 127
except duckdb.Error as e:
    print(str(e).splitlines()[0])

# Тип столбца строгий: DuckDB приводит значение или говорит об ошибке
con.execute("CREATE TABLE fares (amount INTEGER)")
con.execute("INSERT INTO fares VALUES (25), ('10')")      # '10' превратилось в число
print(con.execute("SELECT amount, typeof(amount) FROM fares ORDER BY amount").fetchall())
try:
    con.execute("INSERT INTO fares VALUES ('abc')")
except duckdb.Error as e:
    print(str(e).splitlines()[0])

con.execute("CREATE TABLE labels (amount VARCHAR)")
con.execute("INSERT INTO labels VALUES (25)")             # число стало текстом
print(con.execute("SELECT amount, typeof(amount) FROM labels").fetchall())

# Есть настоящие BOOLEAN, BLOB и TIMESTAMP
print(con.execute("SELECT typeof(true), typeof('\\xAA\\xBB'::BLOB), typeof(TIMESTAMP '2026-01-05 10:00:00')").fetchone())
