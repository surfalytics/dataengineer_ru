"""Глава 16: локальная версия Glue job «streams by category» и его unit-тест.

В книге job читает таблицу streaming_films из Glue Data Catalog, считает
стримы по категории фильма и пишет Parquet в S3. Здесь то же самое на DuckDB.
Данные генерируются с фиксированным seed.
"""
import random

import duckdb

CATEGORIES = ["Action", "Comedy", "Drama", "Sci-Fi"]


def make_streaming_films(con, n=200, seed=16):
    """Создаёт таблицу streaming_films: одна строка = один просмотр фильма."""
    rng = random.Random(seed)
    rows = [(i, rng.choice(CATEGORIES)) for i in range(1, n + 1)]
    con.execute("CREATE OR REPLACE TABLE streaming_films (stream_id INTEGER, category_name VARCHAR)")
    con.executemany("INSERT INTO streaming_films VALUES (?, ?)", rows)


def streams_by_category(con):
    """Тот же SQL, что в Glue job книги."""
    return con.execute(
        """
        SELECT category_name, count(category_name) AS streams
        FROM streaming_films
        GROUP BY category_name
        ORDER BY category_name
        """
    ).fetchall()


def test_streams_by_category():
    """Unit-тест: CodeBuild запускал бы такой тест перед выкладкой кода."""
    con = duckdb.connect()
    con.execute("CREATE TABLE streaming_films (stream_id INTEGER, category_name VARCHAR)")
    con.execute("INSERT INTO streaming_films VALUES (1,'Drama'),(2,'Drama'),(3,'Comedy')")
    assert streams_by_category(con) == [("Comedy", 1), ("Drama", 2)]
    print("unit-тест: ok")


if __name__ == "__main__":
    test_streams_by_category()
    con = duckdb.connect()
    make_streaming_films(con)
    for category, streams in streams_by_category(con):
        print(f"{category:<8} {streams}")
    total = con.execute("SELECT count(*) FROM streaming_films").fetchone()[0]
    print("всего стримов:", total)
