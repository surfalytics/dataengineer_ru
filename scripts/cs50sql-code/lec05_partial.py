# Индекс по части строк (partial index): DuckDB его не умеет. Смотрим ошибку
# и считаем, сколько строк попало бы в такой индекс.
import duckdb

con = duckdb.connect()
con.sql("""
    CREATE TABLE movies AS
    SELECT i AS id, 'Movie ' || i AS title, 1950 + i % 74 AS year
    FROM range(1, 400001) AS t(i)
""")

try:
    con.sql("CREATE INDEX recents ON movies (title) WHERE year = 2023")
except duckdb.Error as e:
    print(type(e).__name__ + ":", str(e))

all_rows = con.sql("SELECT count(*) FROM movies").fetchone()[0]
recent = con.sql("SELECT count(*) FROM movies WHERE year = 2023").fetchone()[0]
print(f"В полном индексе {all_rows:,} записей, в индексе по 2023 году было бы {recent:,}")
print(f"Доля: {recent / all_rows:.1%}")
