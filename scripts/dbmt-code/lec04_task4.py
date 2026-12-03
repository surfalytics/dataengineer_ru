# Задача 4: проверяем зависимость на данных и ищем «случайные» зависимости.
from itertools import permutations

import duckdb

con = duckdb.connect()                    # база в памяти
con.sql("""
CREATE TABLE student AS
SELECT * FROM (VALUES
  (123, 'Amy',    'Palo Alto', 101, 'Gunn',      'Palo Alto', 3.9,  1),
  (123, 'Amy',    'Palo Alto', 102, 'Paly',      'Palo Alto', 3.9,  1),
  (234, 'Bob',    'Austin',    201, 'Westlake',  'Austin',    3.6,  2),
  (345, 'Craig',  'Seattle',   301, 'Jefferson', 'Seattle',   3.6,  2),
  (456, 'Doris',  'Boston',    401, 'Jefferson', 'Boston',    3.2,  3),
  (567, 'Edward', 'Boston',    401, 'Jefferson', 'Boston',    3.95, 1)
) AS t(ssn, s_name, address, hs_code, hs_name, hs_city, gpa, priority)
""")


def fd_holds(table, left, right):
    """True, если в таблице нет групп с равными left и разными right."""
    l = ", ".join(left)
    r = ", ".join(right)
    bad = con.sql(f"""
        SELECT count(*) FROM (
            SELECT {l} FROM {table} GROUP BY {l}
            HAVING count(DISTINCT ({r})) > 1)
    """).fetchone()[0]
    return bad == 0


print("gpa -> priority:", fd_holds("student", ["gpa"], ["priority"]))
print("priority -> gpa:", fd_holds("student", ["priority"], ["gpa"]))

cols = [c[0] for c in con.sql("DESCRIBE student").fetchall()]
found = [(a, b) for a, b in permutations(cols, 2) if fd_holds("student", [a], [b])]
print("Зависимостей вида X -> Y на этих данных:", len(found))
for a, b in found:
    if a in ("s_name", "address", "hs_name", "hs_city", "gpa", "priority"):
        print(" ", a, "->", b)
