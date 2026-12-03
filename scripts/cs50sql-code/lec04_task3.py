# Задание 3: по одному представлению на каждый год, в цикле.
import duckdb

con = duckdb.connect()
con.sql("CREATE TABLE books (id INTEGER, title VARCHAR, year INTEGER)")
con.sql("""
    INSERT INTO books VALUES
        (1, 'Boulder', 2023), (4, 'Standing Heavy', 2023),
        (14, 'Paradais', 2022), (15, 'Hurricane Season', 2022),
        (74, 'The White Book', 2021), (78, 'Flights', 2021)
""")

years = [row[0] for row in con.sql("SELECT DISTINCT year FROM books ORDER BY year").fetchall()]
for year in years:
    # год — число из самой базы, поэтому f-строка здесь безопасна
    con.sql(f"CREATE VIEW books_{year} AS SELECT id, title FROM books WHERE year = {year}")

for year in years:
    print(year, con.sql(f"SELECT title FROM books_{year} ORDER BY id").fetchall())
