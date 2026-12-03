# Пример 3: нормализованные SAT и ACT против одной широкой таблицы
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE student AS SELECT * FROM (VALUES (1, 'Ann'), (2, 'Bob'), (3, 'Eva')) t(ssn, name)")
# У каждого студента 4 результата SAT и 3 результата ACT
con.execute("CREATE TABLE sat AS SELECT ssn, 1300 + 50 * ssn + 20 * i AS score FROM student, range(4) r(i)")
con.execute("CREATE TABLE act AS SELECT ssn, 24 + ssn + j AS score FROM student, range(3) r(j)")
# Денормализованное отношение: все пары SAT x ACT каждого студента
con.execute("""CREATE TABLE scores AS
    SELECT s.ssn, s.name, a.score AS sat, b.score AS act
    FROM student s JOIN sat a USING (ssn) JOIN act b USING (ssn)""")

def count(table):
    return con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]

print("строк в 3 нормализованных таблицах:", count("student") + count("sat") + count("act"))
print("строк в одной широкой таблице:", count("scores"))

# Один и тот же запрос: имя и составной балл по ssn
q_norm = """SELECT name, round((max(a.score) / 1600.0 + max(b.score) / 36.0) / 2, 3) AS composite
            FROM student s JOIN sat a USING (ssn) JOIN act b USING (ssn)
            GROUP BY name ORDER BY name"""
q_wide = """SELECT name, round((max(sat) / 1600.0 + max(act) / 36.0) / 2, 3) AS composite
            FROM scores GROUP BY name ORDER BY name"""
print("ответы равны:", con.execute(q_norm).fetchall() == con.execute(q_wide).fetchall())
print(con.execute(q_wide).fetchall())

def joins(query):
    plan = " ".join(row[1] for row in con.execute("EXPLAIN " + query).fetchall())
    return plan.count("HASH_JOIN")

print("соединений в плане, нормализованная схема:", joins(q_norm))
print("соединений в плане, широкая таблица:", joins(q_wide))
