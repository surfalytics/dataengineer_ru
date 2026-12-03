# Задача 3: проверяем декомпозицию без потерь (lossless join) на данных.
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE student AS
SELECT * FROM (VALUES
  (111, 'Amy',  'Palo Alto',  'H1', 'Gunn',           'Palo Alto', 3.9, 1),
  (222, 'Ben',  'Menlo Park', 'H1', 'Gunn',           'Palo Alto', 3.5, 2),
  (333, 'Cara', 'Menlo Park', 'H2', 'Menlo-Atherton', 'Atherton',  3.5, 2),
  (444, 'Dan',  'Oakland',    'H3', 'Oakland Tech',   'Oakland',   3.2, 3),
  (555, 'Amy',  'San Jose',   'H1', 'Gunn',           'Palo Alto', 3.2, 3)
) AS t(ssn, name, addr, hs_code, hs_name, hs_city, gpa, priority)
""")


def check_lossless(table, parts):
    """parts: список списков атрибутов. Возвращает (lost, extra)."""
    cols = ", ".join(r[0] for r in con.execute(f"DESCRIBE {table}").fetchall())
    joined = " NATURAL JOIN ".join(
        f"(SELECT DISTINCT {', '.join(p)} FROM {table})" for p in parts)
    lost = con.execute(
        f"SELECT count(*) FROM (SELECT {cols} FROM {table} "
        f"EXCEPT SELECT {cols} FROM {joined})").fetchone()[0]
    extra = con.execute(
        f"SELECT count(*) FROM (SELECT {cols} FROM {joined} "
        f"EXCEPT SELECT {cols} FROM {table})").fetchone()[0]
    return lost, extra


cases = {
    "школы отдельно": [["ssn", "name", "addr", "hs_code", "gpa", "priority"],
                       ["hs_code", "hs_name", "hs_city"]],
    "общие name и hs_name": [["ssn", "name", "addr", "hs_code", "hs_name", "hs_city"],
                             ["name", "hs_name", "gpa", "priority"]],
    # каждая следующая часть должна иметь общий атрибут с предыдущими
    "четыре части BCNF": [["ssn", "name", "addr", "gpa"], ["ssn", "hs_code"],
                          ["hs_code", "hs_name", "hs_city"], ["gpa", "priority"]],
}
for title, parts in cases.items():
    lost, extra = check_lossless("student", parts)
    print(f"{title}: потеряно {lost}, лишних {extra}, без потерь: {lost == extra == 0}")
