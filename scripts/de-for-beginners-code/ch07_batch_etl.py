"""Глава 7: batch ETL по клиентам пекарни. extract (CSV) -> transform (pandas) -> load (DuckDB)."""
import io

import duckdb
import pandas as pd

# Исходные данные генерируем в коде. В CSV есть дубликат, пропуски и «склеенные» поля.
RAW_CSV = """customerID,name,email,phone,delivery_address,last_delivery,birthday,status
1,Anna,anna@example.com,+44 7700 900001,"12 Baker St,GB,SW1A 1AA","2025-05-01,14:30",1990-03-14,gold
2,Boris,boris@example.com,,"5 Mill Rd,GB,M1 1AE","2025-05-02,09:10",1985-11-02,silver
2,Boris,boris@example.com,,"5 Mill Rd,GB,M1 1AE","2025-05-02,09:10",1985-11-02,silver
3,Clara,,+44 7700 900003,"8 Park Ln,IE,D02 X285","2025-04-28,17:45",1992-07-21,gold
4,Dmitry,dmitry@example.com,+44 7700 900004,"1 Quay St,GB,BS1 4AA","2025-05-03,11:00",1979-01-30,bronze
"""


def extract() -> pd.DataFrame:
    return pd.read_csv(io.StringIO(RAW_CSV))


def transform(df: pd.DataFrame) -> pd.DataFrame:
    # одна строка на клиента: дубликатом считаем совпадение customerID и email
    df = df.drop_duplicates(subset=["customerID", "email"])
    # пропуски не удаляем, а помечаем
    df = df.fillna({"phone": "Unknown", "email": "Unknown"})
    # адрес "улица,страна,индекс" делим на три колонки
    addr = df["delivery_address"].str.split(",", expand=True)
    df = df.assign(address=addr[0], country_code=addr[1], zipcode=addr[2])
    # "дата,время" делим на две колонки
    when = df["last_delivery"].str.split(",", expand=True)
    df = df.assign(last_delivery_date=when[0], last_delivery_time=when[1])
    df = df.drop(columns=["delivery_address", "last_delivery"])
    return df.rename(columns={"birthday": "birth_date", "status": "loyalty_status"})


def load(df: pd.DataFrame, con: duckdb.DuckDBPyConnection) -> int:
    # DuckDB 1.4 пока не читает строковый тип `str` из pandas 3: переводим его в object
    text_cols = [c for c in df.columns if pd.api.types.is_string_dtype(df[c])]
    con.register("clean", df.astype({c: "object" for c in text_cols}))
    # CREATE OR REPLACE: повторный запуск даёт тот же результат (идемпотентность)
    con.execute("CREATE OR REPLACE TABLE customers AS SELECT * FROM clean")
    return con.execute("SELECT count(*) FROM customers").fetchone()[0]


if __name__ == "__main__":
    raw = extract()
    print("extract:", raw.shape[0], "строк,", raw.shape[1], "колонок")
    print("дубликатов:", int(raw.duplicated(subset=["customerID", "email"]).sum()))
    clean = transform(raw)
    print("transform:", clean.shape[0], "строк,", clean.shape[1], "колонок")
    print(list(clean.columns))
    con = duckdb.connect()
    print("load: в таблице customers", load(clean, con), "строк")
    print("повторная загрузка:", load(clean, con), "строк")
    for row in con.execute(
        "SELECT customerID, email, phone, country_code, zipcode, last_delivery_date "
        "FROM customers ORDER BY customerID"
    ).fetchall():
        print(row)
