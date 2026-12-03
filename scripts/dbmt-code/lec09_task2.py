# Три перевода подклассов хранят одни и те же данные (duckdb)
import duckdb

# Объекты: 1 только в S, 2 и 3 в S1, 4 в S2. Подклассы не пересекаются.
data = [(1, "a1", None, None), (2, "a2", "b2", None), (3, "a3", "b3", None), (4, "a4", None, "c4")]
con = duckdb.connect()

# Перевод 1: подкласс хранит ключ и свои атрибуты
con.execute("CREATE TABLE d1_s (k INTEGER PRIMARY KEY, a VARCHAR)")
con.execute("CREATE TABLE d1_s1 (k INTEGER PRIMARY KEY REFERENCES d1_s(k), b VARCHAR)")
con.execute("CREATE TABLE d1_s2 (k INTEGER PRIMARY KEY REFERENCES d1_s(k), c VARCHAR)")
# Перевод 2: подкласс хранит все атрибуты, S только для объектов вне подклассов
con.execute("CREATE TABLE d2_s (k INTEGER PRIMARY KEY, a VARCHAR)")
con.execute("CREATE TABLE d2_s1 (k INTEGER PRIMARY KEY, a VARCHAR, b VARCHAR)")
con.execute("CREATE TABLE d2_s2 (k INTEGER PRIMARY KEY, a VARCHAR, c VARCHAR)")
# Перевод 3: одно большое отношение
con.execute("CREATE TABLE d3 (k INTEGER PRIMARY KEY, a VARCHAR, b VARCHAR, c VARCHAR)")

for k, a, b, c in data:
    con.execute("INSERT INTO d1_s VALUES (?, ?)", (k, a))
    if b:
        con.execute("INSERT INTO d1_s1 VALUES (?, ?)", (k, b))
        con.execute("INSERT INTO d2_s1 VALUES (?, ?, ?)", (k, a, b))
    elif c:
        con.execute("INSERT INTO d1_s2 VALUES (?, ?)", (k, c))
        con.execute("INSERT INTO d2_s2 VALUES (?, ?, ?)", (k, a, c))
    else:
        con.execute("INSERT INTO d2_s VALUES (?, ?)", (k, a))
    con.execute("INSERT INTO d3 VALUES (?, ?, ?, ?)", (k, a, b, c))

q1 = """SELECT s.k, s.a, s1.b, s2.c FROM d1_s s
        LEFT JOIN d1_s1 s1 USING (k) LEFT JOIN d1_s2 s2 USING (k) ORDER BY k"""
q2 = """SELECT * FROM (
          SELECT k, a, NULL AS b, NULL AS c FROM d2_s
          UNION ALL SELECT k, a, b, NULL FROM d2_s1
          UNION ALL SELECT k, a, NULL, c FROM d2_s2) ORDER BY k"""
q3 = "SELECT k, a, b, c FROM d3 ORDER BY k"

results = [con.execute(q).fetchall() for q in (q1, q2, q3)]
print("все три перевода дают те же данные:", results[0] == results[1] == results[2] == data)

for name, tables in [("перевод 1", ["d1_s", "d1_s1", "d1_s2"]),
                     ("перевод 2", ["d2_s", "d2_s1", "d2_s2"]),
                     ("перевод 3", ["d3"])]:
    nulls = 0
    for t in tables:
        cols = [r[0] for r in con.execute(f"DESCRIBE {t}").fetchall()]
        cond = " + ".join(f"({c} IS NULL)::INT" for c in cols)
        nulls += con.execute(f"SELECT coalesce(sum({cond}), 0) FROM {t}").fetchone()[0]
    print(f"{name}: таблиц {len(tables)}, NULL в хранилище {nulls}")
