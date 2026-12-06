"""Глава 3: пакетный ETL на Spark. Postgres + JSON-события -> bronze -> silver (Iceberg).

Запуск: scripts/practical-de-apache-code/practical-python -I scripts/practical-de-apache-code/ch03_batch_etl.py
Spark читает Postgres по JDBC (база ch03, пользователь только для чтения) и пишет таблицы Iceberg
в каталог Hadoop во временной папке. Данные детерминированы: SQL с generate_series и random.Random(3).
"""
import json
import random
import shutil
import tempfile
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, concat_ws, expr, hour, regexp_extract, to_date, upper, when, lit

PG = "jdbc:postgresql://postgres:5432"
WAREHOUSE = tempfile.mkdtemp(prefix="ch03-warehouse-")
EVENTS = tempfile.mkdtemp(prefix="ch03-events-")

spark = (
    SparkSession.builder.master("local[2]").appName("ch03-batch-etl")
    .config("spark.ui.enabled", "false")
    .config("spark.sql.session.timeZone", "UTC")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.lake", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.lake.type", "hadoop")
    .config("spark.sql.catalog.lake.warehouse", WAREHOUSE)
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")


def pg_run(db, user, password, statements):
    """Выполняет SQL в Postgres через JDBC-драйвер внутри JVM Spark (psql в образе нет)."""
    jvm = spark._jvm
    jvm.java.lang.Class.forName("org.postgresql.Driver")
    conn = jvm.java.sql.DriverManager.getConnection(f"{PG}/{db}", user, password)
    try:
        st = conn.createStatement()
        for s in statements:
            st.execute(s)
    finally:
        conn.close()


# ---------- 1. Источник: база ch03 в Postgres и пользователь только для чтения ----------
pg_run("postgres", "postgres", "postgres", [
    "DROP DATABASE IF EXISTS ch03 WITH (FORCE)",
    "DROP ROLE IF EXISTS ch03_etl",
    "DROP ROLE IF EXISTS ch03_readonly",
    "CREATE DATABASE ch03",
])
pg_run("ch03", "postgres", "postgres", [
    """CREATE TABLE users (id SERIAL PRIMARY KEY, first_name VARCHAR(100), last_name VARCHAR(100),
       email VARCHAR(255), created_at TIMESTAMP, updated_at TIMESTAMP)""",
    """CREATE TABLE items (id SERIAL PRIMARY KEY, name VARCHAR(100), category VARCHAR(100),
       price DECIMAL(7,2), inventory INT, created_at TIMESTAMP, updated_at TIMESTAMP)""",
    """CREATE TABLE purchases (id SERIAL PRIMARY KEY, user_id BIGINT REFERENCES users(id),
       item_id BIGINT REFERENCES items(id), quantity INT DEFAULT 1, purchase_price DECIMAL(12,2),
       created_at TIMESTAMP, updated_at TIMESTAMP)""",
    """INSERT INTO users (first_name, last_name, email, created_at, updated_at)
       SELECT (ARRAY['Anna','Boris','Chen','Dina','Egor','Farid','Gita'])[i % 7 + 1],
              (ARRAY['Ivanov','Petrov','Smith','Khan','Lopez'])[i % 5 + 1],
              CASE WHEN i % 17 = 0 THEN NULL WHEN i % 23 = 0 THEN 'broken-email'
                   ELSE 'user' || i || '@example.com' END,
              ts, ts + interval '1 hour'
       FROM (SELECT i, timestamp '2025-06-20 08:00' + (i % 5) * interval '1 day'
                          + (i % 24) * interval '1 hour' AS ts FROM generate_series(1, 200) i) s""",
    """INSERT INTO items (name, category, price, inventory, created_at, updated_at)
       SELECT 'Item ' || i, (ARRAY['books','toys','garden','sports','kitchen'])[i % 5 + 1],
              CASE WHEN i = 13 THEN -5.00 ELSE (i * 7) % 90 + 5.99 END, i * 3,
              timestamp '2025-06-01 00:00', timestamp '2025-06-01 00:00'
       FROM generate_series(1, 50) i""",
    """INSERT INTO purchases (user_id, item_id, quantity, purchase_price, created_at, updated_at)
       SELECT (i * 37) % 200 + 1, (i * 11) % 50 + 1, i % 4 + 1, ((i * 13) % 900 + 100) / 10.0, ts, ts
       FROM (SELECT i, timestamp '2025-06-20 00:00' + (i % 5) * interval '1 day'
                          + (i % 24) * interval '1 hour' + (i % 60) * interval '1 minute' AS ts
             FROM generate_series(1, 1000) i) s""",
    "CREATE ROLE ch03_readonly",
    "GRANT CONNECT ON DATABASE ch03 TO ch03_readonly",
    "GRANT USAGE ON SCHEMA public TO ch03_readonly",
    "GRANT SELECT ON ALL TABLES IN SCHEMA public TO ch03_readonly",
    "CREATE ROLE ch03_etl LOGIN PASSWORD 'etlpassword'",
    "GRANT ch03_readonly TO ch03_etl",
])

# Пользователь ETL не может менять источник
try:
    pg_run("ch03", "ch03_etl", "etlpassword", ["DELETE FROM purchases"])
    print("DELETE: разрешён (плохо)")
except Exception as e:
    msg = next((l for l in str(e).split("\n") if "permission denied" in l), "другая ошибка")
    print("DELETE от имени ch03_etl:", "ERROR: " + msg.split("ERROR: ")[-1].strip())

# События просмотров: JSON-файлы в папке (замена бакета MinIO)
rnd = random.Random(3)
for part in range(3):
    with open(Path(EVENTS) / f"events-{part}.json", "w") as f:
        for _ in range(100):
            r = rnd.random()
            url = "/home" if r < 0.1 else "/cart" if r < 0.15 else "/products/999" if r < 0.2 \
                else f"/products/{rnd.randint(1, 50)}"
            ts = f"2025-06-{rnd.randint(20, 24)}T{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}:00Z"
            f.write(json.dumps({"user_id": rnd.randint(1, 200), "url": url,
                                "channel": rnd.choice(["web", "mobile"]), "received_at": ts}) + "\n")

# ---------- 2. Namespaces и таблицы bronze / silver ----------
for layer in ("bronze", "silver", "gold"):
    spark.sql(f"CREATE NAMESPACE IF NOT EXISTS lake.{layer}")

TBL = "USING iceberg PARTITIONED BY ({p}) TBLPROPERTIES ('format-version' = '2')"
ddl = {
    "bronze.users": ("id BIGINT, first_name STRING, last_name STRING, email STRING, "
                     "created_at TIMESTAMP, updated_at TIMESTAMP", "days(created_at)"),
    "bronze.items": ("id BIGINT, name STRING, category STRING, price DECIMAL(7,2), inventory INT, "
                     "created_at TIMESTAMP, updated_at TIMESTAMP", "category"),
    "bronze.purchases": ("id BIGINT, user_id BIGINT, item_id BIGINT, quantity INT, "
                         "purchase_price DECIMAL(12,2), created_at TIMESTAMP, updated_at TIMESTAMP",
                         "days(created_at)"),
    "bronze.pageviews": ("user_id BIGINT, url STRING, channel STRING, received_at TIMESTAMP",
                         "days(received_at)"),
    "silver.users": ("id BIGINT, first_name STRING, last_name STRING, email STRING, created_at TIMESTAMP, "
                     "updated_at TIMESTAMP, valid_email BOOLEAN, full_name STRING", "days(created_at)"),
    "silver.items": ("id BIGINT, name STRING, category STRING, price DECIMAL(7,2), inventory INT, "
                     "created_at TIMESTAMP, updated_at TIMESTAMP", "category"),
    "silver.purchases_enriched": ("id BIGINT, user_id BIGINT, item_id BIGINT, quantity INT, "
                                  "purchase_price DECIMAL(12,2), total_price DECIMAL(14,2), user_email STRING, "
                                  "item_name STRING, item_category STRING, purchase_date DATE, purchase_hour INT, "
                                  "created_at TIMESTAMP, updated_at TIMESTAMP", "days(created_at)"),
    "silver.pageviews_by_items": ("user_id BIGINT, item_id BIGINT, page STRING, item_name STRING, "
                                  "item_category STRING, channel STRING, received_at TIMESTAMP",
                                  "days(received_at)"),
}
for name, (cols, part) in ddl.items():
    spark.sql(f"CREATE TABLE IF NOT EXISTS lake.{name} ({cols}) " + TBL.format(p=part))
print("Таблицы bronze:", sorted(r.tableName for r in spark.sql("SHOW TABLES IN lake.bronze").collect()))
print("Таблицы silver:", sorted(r.tableName for r in spark.sql("SHOW TABLES IN lake.silver").collect()))

# ---------- 3. Загрузка в bronze: Postgres по JDBC и JSON из папки ----------
CASTS = {
    "users": ["id:long", "first_name:string", "last_name:string", "email:string",
              "created_at:timestamp", "updated_at:timestamp"],
    "items": ["id:long", "name:string", "category:string", "price:decimal(7,2)", "inventory:int",
              "created_at:timestamp", "updated_at:timestamp"],
    "purchases": ["id:long", "user_id:long", "item_id:long", "quantity:int", "purchase_price:decimal(12,2)",
                  "created_at:timestamp", "updated_at:timestamp"],
}
for table, casts in CASTS.items():
    df = (spark.read.format("jdbc").option("driver", "org.postgresql.Driver")
          .option("url", f"{PG}/ch03").option("dbtable", table)
          .option("user", "ch03_etl").option("password", "etlpassword").load())
    df = df.select(*[col(c.split(":")[0]).cast(c.split(":")[1]) for c in casts])
    df.write.format("iceberg").mode("overwrite").save(f"lake.bronze.{table}")

pv = spark.read.json(EVENTS).select(
    col("user_id").cast("long"), col("url").cast("string"),
    col("channel").cast("string"), col("received_at").cast("timestamp"))
pv.write.format("iceberg").mode("overwrite").save("lake.bronze.pageviews")
for t in ("users", "items", "purchases", "pageviews"):
    print(f"bronze.{t}:", spark.table(f"lake.bronze.{t}").count(), "строк")

# ---------- 4. bronze -> silver ----------
b_users, b_items = spark.table("lake.bronze.users"), spark.table("lake.bronze.items")
b_purch, b_pv = spark.table("lake.bronze.purchases"), spark.table("lake.bronze.pageviews")

EMAIL_RE = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
silver_users = (b_users
                .withColumn("valid_email", col("email").rlike(EMAIL_RE))
                .withColumn("full_name", concat_ws(" ", col("first_name"), col("last_name"))))
silver_items = (b_items
                .withColumn("price", when(col("price") < 0, lit(0)).otherwise(col("price")).cast("decimal(7,2)"))
                .withColumn("category", upper(col("category"))))
silver_purch = (b_purch
                .join(b_users, b_purch.user_id == b_users.id, "left")
                .join(b_items, b_purch.item_id == b_items.id, "left")
                .select(b_purch.id, b_purch.user_id, b_purch.item_id, b_purch.quantity, b_purch.purchase_price,
                        (col("quantity") * col("purchase_price")).cast("decimal(14,2)").alias("total_price"),
                        b_users.email.alias("user_email"), b_items.name.alias("item_name"),
                        b_items.category.alias("item_category"),
                        to_date(b_purch.created_at).alias("purchase_date"),
                        hour(b_purch.created_at).alias("purchase_hour"),
                        b_purch.created_at, b_purch.updated_at))
# Spark 4: ANSI включён, cast('' as bigint) падает. Поэтому try_cast.
pv_item = (b_pv
           .withColumn("page", regexp_extract(col("url"), r"^/([^/]+)/\d+$", 1))
           .withColumn("item_id", expr(r"try_cast(regexp_extract(url, '/(\\d+)$', 1) AS bigint)"))
           .filter(col("item_id").isNotNull()))
silver_pv = (pv_item.join(b_items, pv_item.item_id == b_items.id, "left")
             .select(pv_item.user_id, pv_item.item_id, pv_item.page, b_items.name.alias("item_name"),
                     b_items.category.alias("item_category"), pv_item.channel, pv_item.received_at))


def load_silver():
    for name, df in (("users", silver_users), ("items", silver_items),
                     ("purchases_enriched", silver_purch), ("pageviews_by_items", silver_pv)):
        target = spark.table(f"lake.silver.{name}").columns
        df.select(*target).writeTo(f"lake.silver.{name}").overwritePartitions()


load_silver()
load_silver()  # второй запуск: результат тот же, это проверка идемпотентности

# ---------- 5. Проверка silver ----------
for t in ("users", "items", "purchases_enriched", "pageviews_by_items"):
    print(f"silver.{t}:", spark.table(f"lake.silver.{t}").count(), "строк")
print("--- valid_email")
spark.sql("SELECT valid_email, count(*) AS users FROM lake.silver.users GROUP BY 1 ORDER BY 1").show()
print("--- цена и категория")
spark.sql("SELECT id, name, category, price FROM lake.silver.items WHERE id IN (13, 14) ORDER BY id").show()
print("--- purchases_enriched")
spark.sql("""SELECT id, user_email, item_name, quantity, purchase_price, total_price, purchase_date, purchase_hour
             FROM lake.silver.purchases_enriched ORDER BY id LIMIT 3""").show(truncate=False)
print("--- pageviews: что осталось после фильтра")
print("bronze:", b_pv.count(), "-> silver:", spark.table("lake.silver.pageviews_by_items").count())
spark.sql("""SELECT count(*) AS no_item_in_catalog FROM lake.silver.pageviews_by_items
             WHERE item_name IS NULL""").show()
print("--- partition в silver.purchases_enriched")
spark.sql("""SELECT partition.created_at_day AS day, record_count
             FROM lake.silver.purchases_enriched.partitions ORDER BY 1""").show()
print("--- snapshot silver.users после двух запусков")
spark.sql("SELECT operation, count(*) AS n FROM lake.silver.users.snapshots GROUP BY 1").show()

spark.stop()
shutil.rmtree(WAREHOUSE, ignore_errors=True)
shutil.rmtree(EVENTS, ignore_errors=True)
