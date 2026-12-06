import operator
import re

import duckdb

con = duckdb.connect()
con.execute("""
create table customers as
select * from (values
  (1, 'Anna',  'anna@mail.com', 'NY',       '10001'),
  (2, 'Boris', 'boris@mail.com', 'New York', '10002'),
  (3, 'Chen',  'anna@gmail',    'CA',       '9001'),
  (4, 'Dina',  'dina@mail.com', 'CA',       '90001'),
  (5, 'Eli',   NULL,            'NY',       '10003')
) t(id, name, email, state, zip)
""")

# Data profiling: статистика по столбцу, без оценки «хорошо или плохо»
for col in ["email", "state"]:
    print(col, con.sql(f"""
      select count(*) - count({col}) as missing,
             count(distinct {col}) as distinct_values,
             count(*) filter (where {col} in
               (select {col} from customers group by 1 having count(*) = 1)) as unique_values,
             min(length({col})) as min_len, max(length({col})) as max_len
      from customers""").fetchone())

# Data quality: правила в стиле DQDL проверяют конкретные значения
OPS = {">": operator.gt, ">=": operator.ge, "=": operator.eq}


def check(rule):
    n = con.sql("select count(*) from customers").fetchone()[0]
    if m := re.fullmatch(r'ColumnExists "(\w+)"', rule):
        cols = [r[0] for r in con.sql("describe customers").fetchall()]
        return m[1] in cols
    if m := re.fullmatch(r'Completeness "(\w+)" (>=?) ([\d.]+)', rule):
        share = con.sql(f"select count({m[1]}) from customers").fetchone()[0] / n
        return OPS[m[2]](share, float(m[3]))
    if m := re.fullmatch(r'ColumnLength "(\w+)" = (\d+)', rule):
        bad = con.sql(f"select count(*) from customers where length({m[1]}) != {m[2]}").fetchone()[0]
        return bad == 0
    if m := re.fullmatch(r"RowCount between (\d+) and (\d+)", rule):
        return int(m[1]) <= n <= int(m[2])
    if m := re.fullmatch(r'ValidEmail "(\w+)"', rule):  # наше правило: «собака» и точка в домене
        bad = con.sql(f"""select count(*) from customers where {m[1]} is not null
                          and not regexp_matches({m[1]}, '^[^@]+@[^@]+\\.[^@]+$')""").fetchone()[0]
        return bad == 0
    raise ValueError(rule)


for rule in [
    'ColumnExists "date_of_birth"',
    'Completeness "email" > 0.95',
    'ColumnLength "zip" = 5',
    "RowCount between 3 and 10",
    'ValidEmail "email"',
]:
    print("PASS" if check(rule) else "FAIL", rule)
