"""Глава 8: локальная версия recipe из Glue DataBrew.

Шаги книги: left join customer и address по address_id, оставить 7 колонок,
имена с заглавной буквы, email в нижнем регистре, записать CSV.
Данные заданы прямо в коде. Ничего не запускается в AWS.
"""
import tempfile
from pathlib import Path

import duckdb

con = duckdb.connect()

# Исходные таблицы: имена в верхнем регистре, как в MySQL-базе книги
con.execute("""
CREATE TABLE customer AS SELECT * FROM (VALUES
    (1, 'MARY',     'SMITH',    'MARY.SMITH@EXAMPLE.ORG',         5),
    (2, 'PATRICIA', 'JOHNSON',  'PATRICIA.JOHNSON@EXAMPLE.ORG',   6),
    (3, 'LINDA',    'WILLIAMS', 'LINDA.WILLIAMS@EXAMPLE.ORG',     7),
    (4, 'BARBARA',  'JONES',    'BARBARA.JONES@EXAMPLE.ORG',     99)
) t(customer_id, first_name, last_name, email, address_id)
""")
con.execute("""
CREATE TABLE address AS SELECT * FROM (VALUES
    (5, '47 Lake Drive',  'Alberta',  '36693', 'x'),
    (6, '28 Hill Street', 'QLD',      '61119', 'y'),
    (7, '23 Main Road',   'Nagasaki', '90922', 'z')
) t(address_id, address, district, postal_code, phone)
""")

# Шаг 1 recipe: left join + только нужные колонки
con.execute("""
CREATE VIEW joined AS
SELECT c.customer_id, c.first_name, c.last_name, c.email,
       a.address, a.district, a.postal_code
FROM customer c LEFT JOIN address a ON c.address_id = a.address_id
""")

# Шаги 2-4: capital case для имён, lowercase для email
con.execute("""
CREATE VIEW mailing_list AS
SELECT customer_id,
       upper(first_name[1]) || lower(first_name[2:]) AS first_name,
       upper(last_name[1])  || lower(last_name[2:])  AS last_name,
       lower(email) AS email,
       address, district, postal_code
FROM joined ORDER BY customer_id
""")

# Job: записать CSV (в AWS это был бы файл в S3)
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "mailing-list.csv"
    con.execute(f"COPY mailing_list TO '{out}' (HEADER, DELIMITER ',')")
    print(out.read_text().strip())
