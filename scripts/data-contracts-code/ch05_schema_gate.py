import duckdb

# Источник истины о схеме (роль Schema Registry или каталога данных)
REGISTRY = {"shipment_id": "BIGINT", "status": "VARCHAR", "updated_at": "TIMESTAMP"}
BASE_DDL = "CREATE TABLE shipments (shipment_id BIGINT, status VARCHAR, updated_at TIMESTAMP)"

PULL_REQUESTS = {
    "PR-101 правка комментария":          ([], {}),
    "PR-102 переименовать status в state": (["ALTER TABLE shipments RENAME COLUMN status TO state"], {}),
    "PR-103 shipment_id стал VARCHAR":     (["ALTER TABLE shipments ALTER shipment_id TYPE VARCHAR"], {}),
    "PR-104 новая колонка + реестр":       (["ALTER TABLE shipments ADD COLUMN carrier VARCHAR"], {"carrier": "VARCHAR"}),
    "PR-105 новая колонка без реестра":    (["ALTER TABLE shipments ADD COLUMN carrier VARCHAR"], {}),
}


def schema_after(migrations):
    """Шаги 2-3: поднимаем временную базу (в CI это Docker), применяем миграции, читаем схему."""
    con = duckdb.connect()
    con.execute(BASE_DDL)
    for sql in migrations:
        con.execute(sql)
    rows = con.execute("SELECT column_name, data_type FROM information_schema.columns "
                       "WHERE table_name = 'shipments' ORDER BY ordinal_position").fetchall()
    return dict(rows)


for name, (migrations, registry_update) in PULL_REQUESTS.items():
    expected = {**REGISTRY, **registry_update}   # реестр меняется в том же PR
    actual = schema_after(migrations)
    diff = [f"{c}: в реестре {expected.get(c, '—')}, в базе {actual.get(c, '—')}"
            for c in {**expected, **actual} if expected.get(c) != actual.get(c)]
    print(f"{name}: {'PASS' if not diff else 'FAIL, слияние заблокировано'}")
    for d in sorted(diff):
        print("  -", d)
