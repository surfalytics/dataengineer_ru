# Задача 2: чистим список пользователей и пишем новый CSV
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("users.csv").write_text(
    "id,email\n"
    "1,  Ann@Example.com \n"
    "2,\n"
    "3,bob@example.com\n"
    "4,not-an-email\n"
    "5,ADA@example.com\n"
)

clean = []
with open("users.csv") as file:
    for row in csv.DictReader(file):
        email = row["email"].strip().lower()
        if "@" in email:
            clean.append({"id": row["id"], "email": email})

with open("clean.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["id", "email"])
    writer.writeheader()
    writer.writerows(sorted(clean, key=lambda row: row["email"]))

print(Path("clean.csv").read_text())
