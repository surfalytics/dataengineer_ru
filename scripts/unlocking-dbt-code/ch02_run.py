"""Глава 2: модель фактов и измерений на dbt + DuckDB. Печатает только стабильные строки."""
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch02_data_modeling"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch02.duckdb", HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

# Сырые данные: в книге их грузит внешний инструмент, у нас это обычный SQL.
con = duckdb.connect(str(HERE / "ch02.duckdb"))
con.execute("create schema raw")
con.execute("""
    create table raw.customer_versions as
    select * from (values
        (1, 'Анна',  'Орлова',  'CA', 1, date '2025-01-01'),
        (1, 'Анна',  'Орлова',  'NY', 1, date '2025-03-01'),
        (2, 'Борис', 'Лебедев', 'TX', 0, date '2025-01-01'),
        (3, 'Вера',  'Мартин',  'CA', 1, date '2025-01-01')
    ) t(customer_id, first_name, last_name, state, is_loyal, valid_from)
""")
con.execute("""
    create table raw.products as
    select * from (values
        (10, 'Кофе 250 г', 'Бакалея', 'Бодрое утро'),
        (20, 'Чай 100 г',  'Бакалея', 'Бодрое утро'),
        (30, 'Кружка',     'Посуда',  'Домашний уют')
    ) t(product_id, product_name, category, brand)
""")
con.execute("""
    create table raw.sale_items as
    select * from (values
        (1, 100, 1, 10, date '2025-02-10', 20.0, 0.0, 2.0,  9.0, 'N', 'Y'),
        (2, 100, 1, 30, date '2025-02-10', 12.0, 2.0, 1.0,  6.0, 'Y', 'Y'),
        (3, 101, 1, 20, date '2025-04-05', 10.0, 0.0, 1.0,  4.0, 'N', 'N'),
        (4, 102, 2, 10, date '2025-02-20', 20.0, 0.0, 2.0,  9.0, 'N', 'N'),
        (5, 103, 3, 30, date '2025-03-15', 12.0, 1.0, 1.0,  6.0, 'Y', 'N')
    ) t(item_id, order_id, customer_id, product_id, sold_at, amount, discount, tax, cost, used_coupon, paid_cash)
""")
con.close()

dbt = dbtRunner()


def run(*args):
    res = dbt.invoke(list(args) + ["--quiet", "--log-level", "none"])
    if res.exception:
        raise res.exception
    return res


def show(title, res):
    print(f"-- {title}")
    for r in sorted(res.result.results, key=lambda r: getattr(r.node, "name", r.node.unique_id)):
        name = getattr(r.node, "name", None) or r.node.unique_id
        print(f"{name}: {r.status}")


show("dbt run", run("run"))
show("dbt test", run("test"))

con = duckdb.connect(str(HERE / "ch02.duckdb"))


def q(title, sql):
    print(f"-- {title}")
    for row in con.execute(sql).fetchall():
        print(tuple(str(v) if hasattr(v, "isoformat") else float(v) if hasattr(v, "as_tuple") else v for v in row))


q("dim_customer (Type 2)", """
    select customer_id, state, date_from, date_to
    from dim_customer order by customer_id, date_from""")
q("порядок колонок dim_customer: первая колонка",
  "select column_name from information_schema.columns where table_name = 'dim_customer' order by ordinal_position limit 1")
q("выручка по штатам, Type 2 (штат на день покупки)", """
    select c.state, sum(f.amount) from fct_sales_line f
    join dim_customer c using (customer_key) group by 1 order by 1""")
q("выручка по штатам, Type 1 (штат из последней версии)", """
    select cur.state, sum(f.amount) from fct_sales_line f
    join dim_customer c using (customer_key)
    join dim_customer cur on cur.customer_id = c.customer_id and cur.date_to is null
    group by 1 order by 1""")
q("fct_sales_line: строк и позиций в заказах", "select count(*), count(distinct sales_line_id) from fct_sales_line")
q("fct_sales_order", "select order_id, total_amount, total_discount, total_profit from fct_sales_order order by 1")
con.close()
