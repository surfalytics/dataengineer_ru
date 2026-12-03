# CREATE TABLE в DuckDB: у каждого столбца должен быть тип. Как посмотреть схему.
import duckdb

con = duckdb.connect()

try:
    con.execute("CREATE TABLE riders (id, name)")        # SQLite это разрешает
except duckdb.Error as e:
    print("без типов нельзя:", str(e).splitlines()[0])

con.execute("CREATE TABLE riders (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE stations (id INTEGER, name VARCHAR, line VARCHAR)")
con.execute("CREATE TABLE visits (rider_id INTEGER, station_id INTEGER)")

# Аналог .schema из SQLite: DuckDB хранит текст CREATE TABLE
print(con.execute("SELECT sql FROM duckdb_tables() WHERE table_name = 'stations'").fetchone()[0])

# Столбцы и типы всех таблиц
rows = con.execute("""
SELECT table_name, column_name, data_type FROM information_schema.columns
WHERE table_schema = 'main' ORDER BY table_name, ordinal_position
""").fetchall()
for table, column, dtype in rows:
    print(f"{table}.{column}: {dtype}")

# Схему удобно держать в файле schema.sql и выполнять целиком
schema = """
CREATE TABLE cards (id INTEGER);
CREATE TABLE swipes (id INTEGER, card_id INTEGER);
"""
con2 = duckdb.connect()
con2.execute(schema)           # несколько команд за один вызов
print(con2.execute("SELECT table_name FROM duckdb_tables() ORDER BY table_name").fetchall())
