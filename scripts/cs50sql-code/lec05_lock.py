# Блокировка файла: второй процесс не может открыть базу, пока её держит первый.
import os
import subprocess
import sys
import tempfile

import duckdb

path = os.path.join(tempfile.mkdtemp(), "bank.duckdb")
con = duckdb.connect(path)  # этот процесс держит файл
con.sql("CREATE TABLE accounts (id INTEGER, balance INTEGER)")

child = """
import duckdb, sys
try:
    duckdb.connect(sys.argv[1])
    print("открыли")
except duckdb.IOException as e:
    print(type(e).__name__ + ":", str(e).split(' "')[0])
"""
result = subprocess.run([sys.executable, "-c", child, path], capture_output=True, text=True)
print("второй процесс:", result.stdout.strip())

con.close()
result = subprocess.run([sys.executable, "-c", child, path], capture_output=True, text=True)
print("после закрытия :", result.stdout.strip())
