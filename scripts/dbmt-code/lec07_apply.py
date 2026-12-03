# Пример 1: зависимость SC -> D работает в одном отношении и пропадает в двух
import duckdb

con = duckdb.connect()

# Одно отношение: UNIQUE (ssn, college) хранит правило «одна заявка в колледж»
con.execute("""
    CREATE TABLE apply (ssn INT, college TEXT, apply_date DATE, major TEXT,
                        UNIQUE (ssn, college))""")
con.execute("INSERT INTO apply VALUES (1, 'Stanford', '2027-01-05', 'CS')")
try:
    con.execute("INSERT INTO apply VALUES (1, 'Stanford', '2027-01-12', 'EE')")
except duckdb.ConstraintException:
    print("apply: вторая заявка в Stanford отклонена")

# Два отношения после декомпозиции по D -> C. Правило SC -> D негде записать.
con.execute("CREATE TABLE college_dates (apply_date DATE PRIMARY KEY, college TEXT)")
con.execute("""CREATE TABLE applications (ssn INT, apply_date DATE, major TEXT,
                                         PRIMARY KEY (ssn, apply_date))""")
con.execute("""INSERT INTO college_dates VALUES
    ('2027-01-05', 'Stanford'), ('2027-01-12', 'Stanford'), ('2027-01-08', 'MIT')""")
con.execute("""INSERT INTO applications VALUES
    (1, '2027-01-05', 'CS'), (1, '2027-01-12', 'EE'), (2, '2027-01-08', 'CS')""")
print("после декомпозиции: обе заявки студента 1 приняты")

# Нарушение видно только после соединения
rows = con.execute("""
    SELECT a.ssn, c.college, count(*) AS n
    FROM applications a JOIN college_dates c USING (apply_date)
    GROUP BY a.ssn, c.college HAVING count(*) > 1""").fetchall()
print("нарушение SC -> D:", rows)
