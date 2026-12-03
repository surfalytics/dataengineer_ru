# Задача 4: проверяем функциональную зависимость на данных. Данные могут её только опровергнуть.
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


def violations(table, lhs, rhs):
    """Сколько значений левой части имеют больше одного значения правой."""
    sql = f"""
        SELECT count(*) FROM (
            SELECT {', '.join(lhs)}
            FROM (SELECT DISTINCT {', '.join(lhs + rhs)} FROM {table})
            GROUP BY {', '.join(lhs)}
            HAVING count(*) > 1)"""
    return con.execute(sql).fetchone()[0]


fds = [
    (["gpa"], ["priority"]),
    (["hs_code"], ["hs_name", "hs_city"]),
    (["ssn"], ["name", "addr", "gpa"]),
    (["name"], ["addr"]),
    (["hs_name"], ["hs_city"]),
]
for lhs, rhs in fds:
    n = violations("student", lhs, rhs)
    verdict = "не нарушена" if n == 0 else f"нарушена ({n})"
    print(f"{', '.join(lhs)} → {', '.join(rhs)}: {verdict}")
