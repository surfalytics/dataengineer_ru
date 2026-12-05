"""Глава 7: четыре компонента на DuckDB. Контракт (JSON) -> каталог (information_schema) -> сравнение -> «CI»."""
import json
import duckdb

# Компонент B: contract definition. Контракт таблицы object_images в стиле книги.
SPEC_IMAGES = json.loads("""
{
  "spec-version": "1.0.0",
  "name": "object-images-contract-spec",
  "namespace": "met-museum-data",
  "dataAssetResourceName": "duckdb://memory/main.object_images",
  "owner": {"name": "Data Engineering Team", "email": "data-eng@museum.org"},
  "schema": {
    "table_name": "object_images",
    "properties": {
      "object_id":         {"constraints": {"data_type": "INTEGER",   "is_nullable": false}},
      "primary_image":     {"constraints": {"data_type": "VARCHAR",   "is_nullable": true}},
      "additional_images": {"constraints": {"data_type": "VARCHAR[]", "is_nullable": true}},
      "created_at":        {"constraints": {"data_type": "TIMESTAMP", "is_nullable": false}}
    }
  }
}
""")

# Контракт для новой таблицы: копия старого с другими колонками.
SPEC_NORMALIZED = json.loads(json.dumps(SPEC_IMAGES))
SPEC_NORMALIZED["name"] = "object-images-normalized-contract-spec"
SPEC_NORMALIZED["dataAssetResourceName"] = "duckdb://memory/main.object_images_normalized"
SPEC_NORMALIZED["schema"] = {
    "table_name": "object_images_normalized",
    "properties": {
        "object_id":        {"constraints": {"data_type": "INTEGER",   "is_nullable": False}},
        "image":            {"constraints": {"data_type": "VARCHAR",   "is_nullable": True}},
        "is_primary_image": {"constraints": {"data_type": "BOOLEAN",   "is_nullable": False}},
        "created_at":       {"constraints": {"data_type": "TIMESTAMP", "is_nullable": False}},
    },
}


# Компонент C: detection. «Каталог» читает только метаданные.
def get_catalog(con):
    rows = con.execute("""SELECT table_name, column_name, data_type, is_nullable
                          FROM information_schema.columns WHERE table_schema = 'main'""").fetchall()
    return {(t, c): {"data_type": d, "is_nullable": n == "YES"} for t, c, d, n in rows}


def detect_coverage(specs, catalog):
    tables = {t for t, _ in catalog}
    return [s["schema"]["table_name"] for s in specs if s["schema"]["table_name"] not in tables]


def detect_violations(specs, catalog):
    found = []
    for s in specs:
        table = s["schema"]["table_name"]
        for col, rule in s["schema"]["properties"].items():
            actual = catalog.get((table, col))
            if actual is None:
                found.append((table, col, "колонка есть в контракте, но не в таблице"))
                continue
            for key, want in rule["constraints"].items():
                if actual[key] != want:
                    found.append((table, col, f"{key}: в таблице {actual[key]}, в контракте {want}"))
    return found


# Компонент D: prevention. Тест падает, если список нарушений не пуст.
def run_checks(title, con, specs):
    catalog = get_catalog(con)
    missing = detect_coverage(specs, catalog)
    violations = detect_violations(specs, catalog)
    print(f"== {title}")
    for t in missing:
        print(f"  покрытие: актива {t} нет в каталоге")
    for t, c, issue in violations:
        print(f"  нарушение: {t}.{c}: {issue}")
    ok = not missing and not violations
    print("  CI:", "OK (код 0)" if ok else "FAIL (код 1)")


con = duckdb.connect()
IMAGES = """CREATE TABLE object_images (object_id INTEGER PRIMARY KEY, primary_image VARCHAR,
            additional_images VARCHAR[], created_at TIMESTAMP NOT NULL)"""
con.execute(IMAGES)
run_checks("1. Исходная схема", con, [SPEC_IMAGES])

con.execute("ALTER TABLE object_images ALTER created_at TYPE VARCHAR")
run_checks("2. Кто-то сменил тип created_at", con, [SPEC_IMAGES])

con.execute("DROP TABLE object_images")
con.execute("""CREATE TABLE object_images (object_id INTEGER PRIMARY KEY, image VARCHAR,
               is_primary_image BOOLEAN NOT NULL, created_at TIMESTAMP NOT NULL)""")
run_checks("3. Нормализация на месте", con, [SPEC_IMAGES])

con.execute("DROP TABLE object_images")
con.execute(IMAGES)
run_checks("4. Старая таблица на месте, новый контракт без таблицы", con, [SPEC_IMAGES, SPEC_NORMALIZED])

con.execute("""CREATE TABLE object_images_normalized (object_id INTEGER PRIMARY KEY, image VARCHAR,
               is_primary_image BOOLEAN NOT NULL, created_at TIMESTAMP NOT NULL)""")
run_checks("5. Обе таблицы и оба контракта", con, [SPEC_IMAGES, SPEC_NORMALIZED])
