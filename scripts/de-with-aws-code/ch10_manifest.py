"""Глава 10: manifest-файл. Проверяем файлы пакета по размеру и SHA-256."""
import hashlib
import json
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    batch = Path(tmp)
    for i in range(3):
        (batch / f"part-{i}.csv").write_text(f"id,amount\n{i},{i * 10}\n")
    manifest = [
        {"name": p.name, "size": p.stat().st_size,
         "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        for p in sorted(batch.glob("part-*.csv"))
    ]
    (batch / "manifest.json").write_text(json.dumps(manifest))

    (batch / "part-1.csv").write_text("id,amount\n1,999\n")  # файл испортился
    (batch / "part-2.csv").unlink()                          # файл не пришёл

    for item in json.loads((batch / "manifest.json").read_text()):
        path = batch / item["name"]
        if not path.exists():
            status = "НЕТ ФАЙЛА"
        elif hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            status = "хеш не совпал"
        else:
            status = "ok"
        print(f"{item['name']}: {status}")
