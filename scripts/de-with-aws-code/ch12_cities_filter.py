"""Глава 12, практика: фильтр «города с населением от N» из примера книги, локально в DuckDB.
Населения округлены и нужны только для примера."""
import duckdb

con = duckdb.connect()
con.sql("""
CREATE TABLE cities AS SELECT * FROM (VALUES
  ('Tokyo',        35.69, 139.69, 37000000),
  ('Delhi',        28.61,  77.21, 32000000),
  ('Shanghai',     31.23, 121.47, 29000000),
  ('Sao Paulo',   -23.55, -46.63, 22000000),
  ('Cairo',        30.04,  31.24, 21000000),
  ('New York',     40.71, -74.01, 19000000),
  ('Lagos',         6.52,   3.38, 15000000),
  ('Moscow',       55.76,  37.62, 12000000),
  ('Madrid',       40.42,  -3.70,  6600000),
  ('Berlin',       52.52,  13.40,  3600000),
  ('Oslo',         59.91,  10.75,   700000),
  ('Zurich',       47.37,   8.54,   400000)
) AS t(city, lat, lng, population)
""")

for limit in (5_000_000, 3_000_000):
    print(f"--- population >= {limit:,}")
    print(con.sql(f"""
        SELECT city, population FROM cities
        WHERE population >= {limit} ORDER BY population DESC
    """).fetchall())
    n = con.sql(f"SELECT count(*) FROM cities WHERE population >= {limit}").fetchone()[0]
    print("городов на карте:", n, "из", con.sql("SELECT count(*) FROM cities").fetchone()[0])
