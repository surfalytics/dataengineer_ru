# Нормализация: одна «плоская» таблица поездок превращается в три таблицы
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE trips_flat AS
SELECT * FROM (VALUES
  (1, 'Charlie', 'Kendall/MIT',   'enter', 10,  5),
  (2, 'Charlie', 'Jamaica Plain', 'exit',   5,  0),
  (3, 'Alice',   'Harvard',       'enter', 10, 20),
  (4, 'Alice',   'Park Street',   'exit',   5, 15),
  (5, 'Bob',     'Alewife',       'enter', 10, 30),
  (6, 'Bob',     'Park Street',   'exit',  10, 20)
) AS t(id, name, station, action, fare, balance)
""")

# Сущности: каждому человеку и каждой станции даём свой id
con.execute("""
CREATE TABLE riders AS
SELECT row_number() OVER (ORDER BY first_id) AS id, name
FROM (SELECT name, min(id) AS first_id FROM trips_flat GROUP BY name)
""")
con.execute("""
CREATE TABLE stations AS
SELECT row_number() OVER (ORDER BY first_id) AS id, station AS name
FROM (SELECT station, min(id) AS first_id FROM trips_flat GROUP BY station)
""")
# Связь «многие ко многим»: visits хранит только id и данные самого визита
con.execute("""
CREATE TABLE visits AS
SELECT f.id, r.id AS rider_id, s.id AS station_id, f.action, f.fare, f.balance
FROM trips_flat f
JOIN riders r ON r.name = f.name
JOIN stations s ON s.name = f.station
""")

print("riders:  ", con.execute("SELECT * FROM riders ORDER BY id").fetchall())
print("stations:", con.execute("SELECT * FROM stations ORDER BY id").fetchall())
print("visits:  ", con.execute("SELECT * FROM visits ORDER BY id LIMIT 2").fetchall(), "...")

# Проверка: JOIN собирает исходную таблицу обратно, ничего не потеряно
lost = con.execute("""
SELECT count(*) FROM (
  SELECT id, name, station, action, fare, balance FROM trips_flat
  EXCEPT
  SELECT v.id, r.name, s.name, v.action, v.fare, v.balance
  FROM visits v JOIN riders r ON r.id = v.rider_id JOIN stations s ON s.id = v.station_id
)""").fetchone()[0]
print("потеряно строк после JOIN:", lost)

# Зачем это нужно: переименуем Charlie, но забудем про вторую строку
con.execute("UPDATE trips_flat SET name = 'Charles' WHERE id = 1")
print("плоская таблица, имена:", con.execute("SELECT DISTINCT name FROM trips_flat ORDER BY name").fetchall())
con.execute("UPDATE riders SET name = 'Charles' WHERE name = 'Charlie'")
print("нормализованная, имена:", con.execute("SELECT name FROM riders ORDER BY id").fetchall())
