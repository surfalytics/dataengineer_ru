# Задача 5: ключи отношения application и проверка «следует ли зависимость».
import duckdb

from lec04_closure import find_keys, follows

attrs = ["ssn", "college", "state", "apply_date", "major"]
fds = [
    (["college"], ["state", "apply_date"]),     # у колледжа один штат и один срок
    (["ssn", "college"], ["major"]),            # одна специальность на колледж
]
keys = find_keys(attrs, fds)
print("Ключи:", keys)
print("ssn, college -> apply_date следует:", follows(fds, ["ssn", "college"], ["apply_date"]))
print("ssn -> major следует:", follows(fds, ["ssn"], ["major"]))

# Проверяем ключ на данных: строк столько же, сколько разных пар
con = duckdb.connect()
con.sql("""
CREATE TABLE application AS
SELECT * FROM (VALUES
  (123, 'Stanford', 'CA', DATE '2026-01-05', 'CS'),
  (123, 'Berkeley', 'CA', DATE '2026-01-10', 'EE'),
  (123, 'MIT',      'MA', DATE '2026-01-01', 'CS'),
  (234, 'Stanford', 'CA', DATE '2026-01-05', 'biology'),
  (234, 'MIT',      'MA', DATE '2026-01-01', 'CS'),
  (345, 'Cornell',  'NY', DATE '2026-01-02', 'EE'),
  (345, 'MIT',      'MA', DATE '2026-01-01', 'EE')
) AS t(ssn, college, state, apply_date, major)
""")
print(con.sql("""
    SELECT count(*) AS rows_total,
           count(DISTINCT (ssn, college)) AS pairs
    FROM application
""").fetchall())
