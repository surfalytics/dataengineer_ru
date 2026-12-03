# Ограничения: база сама отказывает в неверных данных
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE riders (id INTEGER, name VARCHAR, PRIMARY KEY (id));
CREATE TABLE stations (
    id INTEGER, name VARCHAR NOT NULL UNIQUE, line VARCHAR NOT NULL,
    PRIMARY KEY (id)
);
CREATE TABLE visits (
    rider_id INTEGER, station_id INTEGER,
    FOREIGN KEY (rider_id) REFERENCES riders(id),
    FOREIGN KEY (station_id) REFERENCES stations(id)
);
""")

def attempt(sql):
    try:
        con.execute(sql)
        print("ok      ", sql)
    except duckdb.Error as e:
        print("ОШИБКА  ", sql, "\n         ->", str(e).splitlines()[0])

attempt("INSERT INTO riders VALUES (1, 'Alice')")
attempt("INSERT INTO riders VALUES (1, 'Bob')")                      # id уже занят
attempt("INSERT INTO stations VALUES (1, 'Harvard', 'Red')")
attempt("INSERT INTO stations VALUES (2, 'Harvard', 'Red')")         # имя повторяется
attempt("INSERT INTO stations VALUES (3, NULL, 'Red')")              # имени нет
attempt("INSERT INTO visits VALUES (1, 1)")
attempt("INSERT INTO visits VALUES (1, 99)")                         # станции 99 нет
attempt("INSERT INTO visits VALUES (1, 1)")                          # повтор разрешён

# Составной первичный ключ запрещает и такой повтор
con.execute("CREATE TABLE visits_pk (rider_id INTEGER, station_id INTEGER, PRIMARY KEY (rider_id, station_id))")
attempt("INSERT INTO visits_pk VALUES (1, 1)")
attempt("INSERT INTO visits_pk VALUES (1, 1)")

# У таблицы без своего ключа есть скрытый номер строки
print(con.execute("SELECT rowid, rider_id, station_id FROM visits ORDER BY rowid").fetchall())
