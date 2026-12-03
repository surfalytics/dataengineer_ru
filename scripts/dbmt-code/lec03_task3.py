# Задача 3: проверка многозначной зависимости ssn ->> college
import duckdb


def mvd_holds(con, table, key, a, b):
    """Для каждого значения key есть все комбинации значений a и b?"""
    q = f"""
        SELECT count(*) FROM (
            SELECT {key}, count(*) AS n, count(DISTINCT {a}) * count(DISTINCT {b}) AS need
            FROM {table} GROUP BY {key}
        ) WHERE n <> need
    """
    return con.sql(q).fetchone()[0] == 0


con = duckdb.connect()
con.sql("""
    CREATE TABLE full_t AS
    SELECT 1 AS ssn, college, hobby
    FROM (VALUES ('Stanford'), ('MIT')) c(college), (VALUES ('tennis'), ('trumpet')) h(hobby)
""")
con.sql("CREATE TABLE broken_t AS SELECT * FROM full_t WHERE NOT (college = 'MIT' AND hobby = 'trumpet')")

print("полное отношение:", mvd_holds(con, "full_t", "ssn", "college", "hobby"))
print("без одной комбинации:", mvd_holds(con, "broken_t", "ssn", "college", "hobby"))
