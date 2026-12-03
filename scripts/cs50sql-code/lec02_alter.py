# ALTER TABLE и итоговая схема: карты (cards), станции (stations), проходы (swipes)
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE riders (id INTEGER, name VARCHAR, PRIMARY KEY (id));
CREATE TABLE stations (id INTEGER, name VARCHAR NOT NULL UNIQUE, line VARCHAR NOT NULL, PRIMARY KEY (id));
CREATE TABLE visits (
    rider_id INTEGER, station_id INTEGER,
    FOREIGN KEY (rider_id) REFERENCES riders(id),
    FOREIGN KEY (station_id) REFERENCES stations(id)
);
""")

def columns(table):
    return [r[0] for r in con.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table}' ORDER BY ordinal_position").fetchall()]

def attempt(sql):
    try:
        con.execute(sql)
        print("ok     ", sql)
    except duckdb.Error as e:
        print("ОШИБКА ", sql, "\n        ->", str(e).splitlines()[0])

attempt("DROP TABLE riders")                      # на riders ссылается visits
attempt("ALTER TABLE visits RENAME COLUMN rider_id TO card_id")   # столбец входит во внешний ключ
attempt("ALTER TABLE visits ADD COLUMN type VARCHAR")             # новый столбец можно
attempt("ALTER TABLE visits DROP COLUMN type")
print(columns("visits"))

# Осторожно: в DuckDB 1.4 после RENAME таблицы с внешним ключом родителя не удалить
con.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
con.execute("CREATE TABLE child (parent_id INTEGER REFERENCES parent(id))")
con.execute("ALTER TABLE child RENAME TO child2")
con.execute("DROP TABLE child2")
attempt("DROP TABLE parent")

# Проще пересоздать: сначала дочерняя таблица, потом родительская
con.execute("DROP TABLE visits")
con.execute("DROP TABLE riders")
con.execute("""
CREATE TABLE cards (id INTEGER, PRIMARY KEY (id));
CREATE TABLE swipes (
    id INTEGER,
    card_id INTEGER,
    station_id INTEGER,
    type VARCHAR NOT NULL CHECK (type IN ('enter', 'exit', 'deposit')),
    datetime TIMESTAMP NOT NULL DEFAULT current_timestamp,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount != 0),
    PRIMARY KEY (id),
    FOREIGN KEY (station_id) REFERENCES stations(id),
    FOREIGN KEY (card_id) REFERENCES cards(id)
);
INSERT INTO cards VALUES (1);
INSERT INTO stations VALUES (1, 'Harvard', 'Red');
""")

attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (1, 1, 1, 'enter', -2.40)")
print(con.execute("SELECT type, amount, datetime IS NOT NULL AS has_time FROM swipes").fetchall())
attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (2, 1, 1, 'bus', -2.40)")
attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (3, 1, 1, 'exit', 0)")
attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (4, 1, 1, 'exit', NULL)")
