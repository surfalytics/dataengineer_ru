"""Глава 6: snapshots на DuckDB. Печатает только стабильные строки."""
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch06_snapshots"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch06.duckdb", HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

DB = str(HERE / "ch06.duckdb")
HASH = "md5(name || '|' || phone || '|' || email)"


def sql(q):
    con = duckdb.connect(DB)
    rows = con.execute(q).fetchall()
    con.close()
    return rows


def sql_run(q):
    con = duckdb.connect(DB)
    con.execute(q)
    con.close()


# Сырые данные: в книге их грузит внешний процесс, у нас это обычный SQL.
sql_run(f"""
    create schema raw;
    create table raw.customers as
    select *, {HASH} as hash_diff from (values
        (1, 'Анна',  '111-01', 'anna@example.com',  timestamp '2023-01-01 10:00:00'),
        (2, 'Борис', '222-02', 'boris@example.com', timestamp '2023-01-01 10:00:00'),
        (3, 'Вера',  '333-03', 'vera@example.com',  timestamp '2023-01-01 10:00:00'),
        (4, 'Глеб',  '444-04', 'gleb@example.com',  timestamp '2023-01-01 10:00:00'),
        (5, 'Дина',  '555-05', 'dina@example.com',  timestamp '2023-01-01 10:00:00')
    ) t(customer_id, name, phone, email, updated_at);
    create table raw.sales as
    select * from (values
        (101, 1, timestamp '2023-02-01 09:00:00'),
        (102, 2, timestamp '2023-02-05 09:00:00'),
        (103, 1, timestamp '2023-09-10 09:00:00'),
        (104, 3, timestamp '2023-03-01 09:00:00')
    ) t(order_id, customer_id, placed_at);
    create table raw.orders as
    select 21 as order_id, 'placed' as status, timestamp '2020-03-06 08:00:00' as updated_at;
""")

dbt = dbtRunner()


def run(*args):
    res = dbt.invoke(list(args) + ["--quiet", "--log-level", "none"])
    if res.exception:
        raise res.exception
    return res


def show(title, res):
    print(f"-- {title}")
    for r in sorted(res.result.results, key=lambda r: r.node.name):
        print(f"{r.node.name}: {r.status}")


def counts():
    for name in ["customers_ts", "customers_check_all", "customers_check_list",
                 "customers_check_hash", "customers_hd_invalidate", "customers_hd_new_record"]:
        n = sql(f"select count(*) from main_snapshots.{name}")[0][0]
        print(f"{name}: строк {n}")


show("dbt snapshot (первый запуск)", run("snapshot"))
counts()

# Меняем источник: телефон Анны (customer 1), почта Бориса (2), Дину (5) удаляем.
sql_run(f"""
    update raw.customers
       set phone = '111-99', updated_at = timestamp '2023-06-01 12:00:00',
           hash_diff = md5(name || '|' || '111-99' || '|' || email)
     where customer_id = 1;
    update raw.customers
       set email = 'boris@new.example.com', updated_at = timestamp '2023-06-02 12:00:00',
           hash_diff = md5(name || '|' || phone || '|' || 'boris@new.example.com')
     where customer_id = 2;
    delete from raw.customers where customer_id = 5;
""")
show("dbt snapshot (после изменений)", run("snapshot"))
counts()

print("-- customers_ts, customer_id = 1")
for r in sql("""select phone, dbt_valid_from, dbt_valid_to from main_snapshots.customers_ts
                where customer_id = 1 order by dbt_valid_from"""):
    print(r)

print("-- customer_id = 2: почту видит только check all")
for name in ["customers_check_all", "customers_check_list", "customers_check_hash"]:
    n = sql(f"select count(*) from main_snapshots.{name} where customer_id = 2")[0][0]
    print(f"{name}: строк {n}")

print("-- check: dbt_valid_from у новой версии = время запуска, а не updated_at")
print(sql("""select dbt_valid_from > timestamp '2024-01-01'
             from main_snapshots.customers_check_all
             where customer_id = 1 and dbt_valid_to is null""")[0][0])

print("-- customer_id = 5 (удалён в источнике)")
print("ignore:", sql("select dbt_valid_to is null from main_snapshots.customers_ts where customer_id = 5")[0][0],
      "(строка всё ещё активна)")
print("invalidate:", sql("select dbt_valid_to is not null from main_snapshots.customers_hd_invalidate where customer_id = 5")[0][0],
      "(строка закрыта)")
rows = sql("""select dbt_is_deleted, dbt_valid_to is null from main_snapshots.customers_hd_new_record
              where customer_id = 5 order by dbt_valid_from, dbt_is_deleted""")
print("new_record:", rows)

print("-- служебные колонки customers_ts и customers_hd_new_record")
for name in ["customers_ts", "customers_hd_new_record"]:
    cols = [c[0] for c in sql(f"select column_name from information_schema.columns "
                              f"where table_schema = 'main_snapshots' and table_name = '{name}' "
                              f"and column_name like 'dbt_%' order by column_name")]
    print(name, cols)

show("dbt run (три способа join со снимком)", run("run"))
for m in ["fct_orders_naive", "fct_orders_active", "fct_orders_point_in_time"]:
    n, d = sql(f"select count(*), count(distinct order_id) from {m}")[0]
    print(f"{m}: строк {n}, разных заказов {d}")
print("-- телефон клиента 1 в заказах 101 (до смены) и 103 (после)")
for m in ["fct_orders_active", "fct_orders_point_in_time"]:
    print(m, sql(f"select order_id, phone from {m} where customer_id = 1 order by order_id"))

# Схема источника меняется: новая колонка, потом удаляем колонку.
sql_run("alter table raw.customers add column birth_year integer")
sql_run("update raw.customers set birth_year = 1990, updated_at = timestamp '2023-07-01 12:00:00' where customer_id = 3")
run("snapshot", "--select", "customers_check_all")
cols = [c[0] for c in sql("select column_name from information_schema.columns where table_schema = 'main_snapshots' "
                           "and table_name = 'customers_check_all' and column_name not like 'dbt_%' order by ordinal_position")]
print("-- новая колонка источника попала в снимок:", cols)
sql_run("alter table raw.customers drop column phone")
sql_run("update raw.customers set updated_at = timestamp '2023-08-01 12:00:00' where customer_id = 4")
run("snapshot", "--select", "customers_check_all")
cols = [c[0] for c in sql("select column_name from information_schema.columns where table_schema = 'main_snapshots' "
                           "and table_name = 'customers_check_all' and column_name not like 'dbt_%' order by ordinal_position")]
print("-- после удаления phone в источнике колонка осталась в снимке:", cols)
print("phone у новой версии клиента 4:",
      sql("select phone from main_snapshots.customers_check_all where customer_id = 4 and dbt_valid_to is null")[0][0])

# Пропущенное изменение: между двумя запусками снимка заказ менялся дважды.
run("snapshot", "--select", "orders_ts")
sql_run("update raw.orders set status = 'shipped', updated_at = timestamp '2020-03-07 22:10:00'")
sql_run("update raw.orders set status = 'placed', updated_at = timestamp '2020-03-07 22:40:00'")
run("snapshot", "--select", "orders_ts")
print("-- заказ 21: в источнике было 3 состояния (placed, shipped, placed), снимок видит")
for r in sql("select status, dbt_valid_from, dbt_valid_to from main_snapshots.orders_ts order by dbt_valid_from"):
    print(r)
