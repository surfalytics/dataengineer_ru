"""Локальная версия Lambda из книги: CSV приходит в landing zone, Parquet уходит в clean zone."""
import tempfile
from pathlib import Path
from urllib.parse import unquote_plus

import duckdb


def lambda_handler(event, landing, clean, catalog):
    results = []
    for record in event["Records"]:
        key = unquote_plus(record["s3"]["object"]["key"])
        # БД и таблица берутся из двух последних папок перед именем файла
        parts = key.split("/")
        db_name, table_name = parts[-3], parts[-2]
        catalog.setdefault(db_name, set()).add(table_name)   # как wr.catalog.create_database
        out_dir = clean / db_name / table_name
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / (Path(key).stem + ".parquet")
        duckdb.execute(f"COPY (SELECT * FROM read_csv('{landing / key}')) "
                       f"TO '{out_file}' (FORMAT parquet)")
        results.append(str(out_file.relative_to(clean)))
    return results


with tempfile.TemporaryDirectory() as tmp:
    landing, clean, catalog = Path(tmp, "landing"), Path(tmp, "clean"), {}
    key = "cleanzonedb/csvtoparquet/test.csv"
    (landing / key).parent.mkdir(parents=True)
    (landing / key).write_text("name,favorite_num\nGareth,23\nTracy,28\nChris,16\nEmma,14\n")

    # Так выглядит событие S3, которое Lambda получает при загрузке файла (сокращённо)
    event = {"Records": [{"s3": {"bucket": {"name": "dataeng-landing-zone-xx"},
                                 "object": {"key": key}}}]}
    print("Ключ в событии:", event["Records"][0]["s3"]["object"]["key"])
    print("Записано:", lambda_handler(event, landing, clean, catalog))
    print("Каталог:", {db: sorted(tables) for db, tables in catalog.items()})
    parquet = clean / "cleanzonedb/csvtoparquet/test.parquet"
    print(duckdb.execute(f"SELECT * FROM read_parquet('{parquet}')").fetchall())
    print(duckdb.execute(f"DESCRIBE SELECT * FROM read_parquet('{parquet}')").fetchall()[0][:2])
