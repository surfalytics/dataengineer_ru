# Функциональная зависимость ssn -> name и BCNF на маленьком отношении
import duckdb

con = duckdb.connect()
con.sql("""
    CREATE TABLE apply (ssn INTEGER, name VARCHAR, college VARCHAR);
    INSERT INTO apply
    SELECT 123, 'Anne', 'college_' || i FROM range(1, 8) t(i);   -- Анна подала в 7 колледжей
    INSERT INTO apply VALUES (456, 'Bob', 'MIT'), (456, 'Bob', 'Stanford');
""")

# 1. Держится ли ssn -> name? Ищем ssn, у которых больше одного имени.
bad = con.sql("SELECT ssn FROM apply GROUP BY ssn HAVING count(DISTINCT name) > 1").fetchall()
print("ssn -> name держится:", len(bad) == 0)

# 2. Левая часть должна быть ключом: один кортеж на каждое значение ssn.
rows, uniq = con.sql("SELECT count(*), count(DISTINCT ssn) FROM apply").fetchone()
print(f"кортежей {rows}, разных ssn {uniq}: ssn ключ -> {rows == uniq}")
print("пар (ssn, name) хранится:", rows, "а разных:", con.sql("SELECT count(*) FROM (SELECT DISTINCT ssn, name FROM apply)").fetchone()[0])

# 3. Декомпозиция по зависимости: имя хранится один раз на ssn
con.sql("CREATE TABLE student AS SELECT DISTINCT ssn, name FROM apply")
con.sql("CREATE TABLE applied AS SELECT DISTINCT ssn, college FROM apply")
rows, uniq = con.sql("SELECT count(*), count(DISTINCT ssn) FROM student").fetchone()
print(f"student: кортежей {rows}, ssn ключ -> {rows == uniq}")

# 4. Ничего не потеряли
lost = con.sql("SELECT * FROM apply EXCEPT SELECT s.ssn, s.name, a.college FROM student s JOIN applied a USING (ssn)").fetchall()
extra = con.sql("SELECT s.ssn, s.name, a.college FROM student s JOIN applied a USING (ssn) EXCEPT SELECT * FROM apply").fetchall()
print("потеряно:", len(lost), "лишнего:", len(extra))
