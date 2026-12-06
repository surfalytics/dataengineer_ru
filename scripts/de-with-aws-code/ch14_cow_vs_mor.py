"""COW и MOR: удаляем и меняем записи в маленькой таблице заказов."""
import pandas as pd

# Часть 1. Арифметика книги: удаляем одного покупателя из 12 месячных partition.
# В каждом partition записи покупателя лежат в одном файле размером 1 GB.
months, file_gb = 12, 1
print(f"COW: перезаписать {months * file_gb} GB; MOR: записать только маленький delete-файл")

# Часть 2. Маленькая модель: 4 файла по 2 строки.
orders = pd.DataFrame({
    "order_id": range(1, 9),
    "user": ["ann", "bob", "ann", "cid", "bob", "dan", "cid", "dan"],
    "amount": [10, 20, 30, 40, 50, 60, 70, 80],
})
files = {f"data-{i}.parquet": orders.iloc[2 * i:2 * i + 2] for i in range(4)}

# COW: находим файлы, где есть строки bob, и переписываем эти файлы целиком.
cow = {}
rewritten = 0
for name, df in files.items():
    if (df["user"] == "bob").any():
        cow[name.replace(".parquet", "-v2.parquet")] = df[df["user"] != "bob"]
        rewritten += 1
    else:
        cow[name] = df
print(f"COW: переписано файлов {rewritten} из {len(files)}")

# MOR: старые файлы не трогаем. Пишем delete-файл с id удалённых строк
# и новый файл с обновлённой строкой (заказ 3: amount 30 -> 99).
ids_deleted = orders.loc[orders["user"] == "bob", "order_id"].tolist() + [3]
delete_file = pd.DataFrame({"order_id": ids_deleted})
update_file = pd.DataFrame({"order_id": [3], "user": ["ann"], "amount": [99]})
print(f"MOR: переписано файлов 0, добавлено 2 маленьких файла: delete ({len(delete_file)} id) и update ({len(update_file)} строка)")

# Чтение MOR: склеиваем базовые файлы, delete-файл и update-файл.
base = pd.concat(files.values())
merged = pd.concat([base[~base["order_id"].isin(delete_file["order_id"])], update_file])
merged = merged.sort_values("order_id").reset_index(drop=True)
print(merged.to_string(index=False))

# Compaction: пишем склеенный результат как новый базовый файл. Delete-файл больше не нужен.
print(f"После compaction: строк {len(merged)}, delete-файлов 0")
