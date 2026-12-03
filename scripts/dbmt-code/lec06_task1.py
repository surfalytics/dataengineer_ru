import duckdb


def mvd_missing(con, table, a, b):
    """Возвращает кортежи, которых не хватает, чтобы выполнялась A ->> B.
    Идея: проекции (A, B) и (A, остальное), соединённые по A, должны дать ровно отношение."""
    cols = [r[0] for r in con.sql(f"DESCRIBE {table}").fetchall()]
    rest = [c for c in cols if c not in a and c not in b]
    ab = ", ".join(a + b)
    ar = ", ".join(a + rest)
    key = ", ".join(a)
    allc = ", ".join(cols)
    return con.sql(f"""
        SELECT {allc}
        FROM (SELECT DISTINCT {ab} FROM {table}) x
        JOIN (SELECT DISTINCT {ar} FROM {table}) y USING ({key})
        EXCEPT
        SELECT {allc} FROM {table}
        ORDER BY ALL
    """).fetchall()


con = duckdb.connect()
con.sql("""
    CREATE TABLE apply_full AS SELECT * FROM (VALUES
        (123, 'Stanford', 'trumpet'), (123, 'Stanford', 'tennis'),
        (123, 'Berkeley', 'trumpet'), (123, 'Berkeley', 'tennis'),
        (234, 'MIT', 'chess'), (234, 'MIT', 'surf'), (234, 'MIT', 'debate')
    ) AS t(ssn, college, hobby)
""")
con.sql("""
    CREATE TABLE apply_sel AS SELECT * FROM (VALUES
        (123, 'Stanford', 'trumpet'), (123, 'Berkeley', 'tennis'), (234, 'MIT', 'chess')
    ) AS t(ssn, college, hobby)
""")

print("apply_full, ssn ->> college:", mvd_missing(con, "apply_full", ["ssn"], ["college"]))
print("apply_full, ssn ->> hobby:", mvd_missing(con, "apply_full", ["ssn"], ["hobby"]))
print("apply_sel, ssn ->> college:", mvd_missing(con, "apply_sel", ["ssn"], ["college"]))
