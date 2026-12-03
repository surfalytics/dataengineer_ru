import duckdb

con = duckdb.connect()
# Пример 2: ssn, college -> date (FD) и ssn, college, date ->> major (MVD).
con.sql("""
    CREATE TABLE r AS SELECT * FROM (VALUES
        (123, 'Stanford', '2026-11-01', 'CS',  'trumpet'),
        (123, 'Stanford', '2026-11-01', 'CS',  'tennis'),
        (123, 'Stanford', '2026-11-01', 'EE',  'trumpet'),
        (123, 'Stanford', '2026-11-01', 'EE',  'tennis'),
        (123, 'Berkeley', '2026-11-05', 'CS',  'tennis'),
        (123, 'Berkeley', '2026-11-05', 'CS',  'surf'),
        (234, 'Stanford', '2026-11-02', 'Bio', 'chess')
    ) AS t(ssn, college, date, major, hobby)
""")

# Шаг 1 по MVD: A1 = (ssn, college, date, major), A2 = (ssn, college, date, hobby).
# Шаг 2 по FD ssn, college -> date: A3 = (ssn, college, date), A4 = (ssn, college, major), A5 = (ssn, college, hobby).
con.sql("CREATE TABLE a3 AS SELECT DISTINCT ssn, college, date FROM r")
con.sql("CREATE TABLE a4 AS SELECT DISTINCT ssn, college, major FROM r")
con.sql("CREATE TABLE a5 AS SELECT DISTINCT ssn, college, hobby FROM r")

for name in ("r", "a3", "a4", "a5"):
    print(name, con.sql(f"SELECT count(*) FROM {name}").fetchone()[0], "строк")

joined = """
    SELECT ssn, college, date, major, hobby
    FROM a3 JOIN a4 USING (ssn, college) JOIN a5 USING (ssn, college)
"""
lost = con.sql(f"SELECT count(*) FROM (SELECT * FROM r EXCEPT {joined})").fetchone()[0]
extra = con.sql(f"SELECT count(*) FROM ({joined} EXCEPT SELECT * FROM r)").fetchone()[0]
print("потеряно:", lost, "лишних:", extra)

dates_in_r = con.sql("SELECT count(date) FROM r").fetchone()[0]
dates_in_a3 = con.sql("SELECT count(date) FROM a3").fetchone()[0]
print("значений date: было", dates_in_r, "стало", dates_in_a3)
