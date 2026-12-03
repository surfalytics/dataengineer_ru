# Многозначная зависимость: C x H кортежей против C + H
import duckdb

con = duckdb.connect()
C, H = 7, 3   # 7 колледжей и 3 школы у одного студента
con.sql(f"""
    CREATE TABLE apply AS
    SELECT 123 AS ssn, 'college_' || c AS college, 'school_' || h AS school
    FROM range(1, {C} + 1) cs(c), range(1, {H} + 1) hs(h)
""")
total = con.sql("SELECT count(*) FROM apply").fetchone()[0]
print(f"C x H = {C} x {H} = {total} кортежей в одном отношении")

# Функциональных зависимостей нет: ssn не определяет ни колледж, ни школу
print("колледжей у ssn:", con.sql("SELECT count(DISTINCT college) FROM apply").fetchone()[0],
      "| школ у ssn:", con.sql("SELECT count(DISTINCT school) FROM apply").fetchone()[0])

# Многозначная зависимость: есть ВСЕ комбинации колледж x школа
c, h = con.sql("SELECT count(DISTINCT college), count(DISTINCT school) FROM apply").fetchone()
print("все комбинации есть:", c * h == total)

# Декомпозиция по 4NF
con.sql("CREATE TABLE applied AS SELECT DISTINCT ssn, college FROM apply")
con.sql("CREATE TABLE attended AS SELECT DISTINCT ssn, school FROM apply")
n1 = con.sql("SELECT count(*) FROM applied").fetchone()[0]
n2 = con.sql("SELECT count(*) FROM attended").fetchone()[0]
print(f"C + H = {n1} + {n2} = {n1 + n2} кортежей в двух отношениях")

back = "SELECT ssn, college, school FROM applied JOIN attended USING (ssn)"
lost = con.sql(f"SELECT * FROM apply EXCEPT ({back})").fetchall()
extra = con.sql(f"({back}) EXCEPT SELECT * FROM apply").fetchall()
print("потеряно:", len(lost), "лишнего:", len(extra))
