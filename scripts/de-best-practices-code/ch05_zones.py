"""Глава 5: набор данных идёт по зонам raw -> bronze -> silver -> gold -> consumption.

Чистый Python, без внешних пакетов. Данные заданы прямо в коде.
Показано три идеи главы:
1. raw хранит данные как пришли, и только заданное число версий;
2. каждый шаг пишет запись в lineage;
3. изменения между зонами едут как поток CDC (create/update/delete).
"""

# --- raw: поставщик прислал файл. Храним как есть. ---
RAW_KEEP = 3  # по контракту держим три последние версии
raw_versions = []


def land_raw(batch_id, rows):
    raw_versions.append({"batch": batch_id, "rows": rows})
    del raw_versions[:-RAW_KEEP]  # старые версии выбрасываем


lineage = []  # метаданные: что и откуда пришло


def log(zone, source, rows_in, rows_out, note):
    lineage.append((zone, source, rows_in, rows_out, note))


land_raw("b1", [
    {"id": "1", "amount": " 10.5 ", "country": "pl"},
    {"id": "2", "amount": "abc", "country": "de"},
    {"id": "3", "amount": "7", "country": "PL"},
])
land_raw("b2", [
    {"id": "1", "amount": "11.0", "country": "PL"},
    {"id": "4", "amount": "3.25", "country": "de"},
    {"id": "8", "amount": "n/a", "country": "de"},
])
land_raw("b3", [{"id": "5", "amount": "8", "country": "DE"}])
land_raw("b4", [{"id": "3", "amount": "7.5", "country": "pl"}])
print("raw хранит версии:", [v["batch"] for v in raw_versions])

# --- bronze: нормализация и очистка. Плохие строки идут в rejects. ---
bronze, rejects = [], []
for v in raw_versions:
    for r in v["rows"]:
        try:
            bronze.append({"id": int(r["id"]), "amount": float(r["amount"].strip()),
                           "country": r["country"].strip().upper(), "batch": v["batch"]})
        except ValueError:
            rejects.append((v["batch"], r["id"], "amount не число"))
log("bronze", "raw " + "+".join(v["batch"] for v in raw_versions),
    sum(len(v["rows"]) for v in raw_versions), len(bronze), f"отклонено {len(rejects)}")

# --- silver: класс Order + обогащение смыслом (название страны) ---
COUNTRY = {"PL": "Poland", "DE": "Germany"}
silver = [{"class": "Order", **r, "country_name": COUNTRY[r["country"]]} for r in bronze]
log("silver", "bronze", len(bronze), len(silver), "класс Order, добавлено country_name")

# --- gold: мастер-данные. Одна строка на id, побеждает последняя версия. ---
gold = {}
for r in silver:  # raw_versions идут от старых к новым
    gold[r["id"]] = r
log("gold", "silver", len(silver), len(gold), "дубликаты по id схлопнуты")

# --- consumption: release set для потребителя ---
release = sorted(({"id": r["id"], "amount": r["amount"], "country": r["country_name"]}
                  for r in gold.values()), key=lambda r: r["id"])
log("consumption", "gold", len(gold), len(release), "release set v1")

print("\nlineage:")
for z, src, n_in, n_out, note in lineage:
    print(f"  {z:<12} из {src:<9} {n_in} -> {n_out}  ({note})")
print("rejects:", rejects)

# --- CDC: поток изменений держит gold и consumption в синхроне ---
changes = [("update", 4, {"amount": 4.0}), ("delete", 5, None),
           ("create", 6, {"amount": 9.0, "country": "Poland"})]
for op, key, data in changes:
    if op == "delete":
        gold.pop(key)
    elif op == "update":
        gold[key].update(data)
    else:
        gold[key] = {"id": key, "amount": data["amount"], "country_name": data["country"]}
    log("gold", "cdc", 1, 1, f"{op} id={key}")

release2 = sorted(({"id": r["id"], "amount": r["amount"], "country": r["country_name"]}
                   for r in gold.values()), key=lambda r: r["id"])
print("\nrelease set после CDC:")
for r in release2:
    print(" ", r)
print("записей в lineage:", len(lineage))
