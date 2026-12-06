"""Глава 9: рекомендации на Spark MLlib (ALS). Postgres -> признаки в Iceberg (gold) -> ALS -> Postgres.

Запуск: scripts/practical-de-apache-code/practical-python -I scripts/practical-de-apache-code/ch09_als.py
Источник: база ch09 в Postgres (просмотры и покупки генерируются с random.Random(9)). Вместо слоя silver из
главы 3 Spark читает эти таблицы напрямую. Таблица gold.als_training_input лежит в каталоге Iceberg типа
Hadoop во временной папке. Рекомендации пишутся в таблицу user_recommendations в Postgres.
"""
import random
import tempfile

from pyspark.ml.feature import StringIndexer
from pyspark.ml.recommendation import ALS
from pyspark.sql import SparkSession
from pyspark.sql.functions import coalesce, col, count, current_timestamp, explode, lit

PG = "jdbc:postgresql://postgres:5432"
PROPS = {"user": "postgres", "password": "postgres", "driver": "org.postgresql.Driver"}
FEATURE_VERSION = "v1.0"
TOP_N = 5

spark = (
    SparkSession.builder.master("local[2]").appName("ch09-als")
    .config("spark.ui.enabled", "false")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.lake", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.lake.type", "hadoop")
    .config("spark.sql.catalog.lake.warehouse", tempfile.mkdtemp(prefix="ch09-warehouse-"))
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")


def pg_run(db, statements):
    """SQL в Postgres через JDBC-драйвер внутри JVM Spark (psql в образе нет)."""
    jvm = spark._jvm
    jvm.java.lang.Class.forName("org.postgresql.Driver")
    conn = jvm.java.sql.DriverManager.getConnection(f"{PG}/{db}", "postgres", "postgres")
    try:
        st = conn.createStatement()
        for s in statements:
            st.execute(s)
    finally:
        conn.close()


def pg_read_query(sql):
    return (spark.read.format("jdbc").option("url", f"{PG}/ch09").option("query", sql)
            .option("user", "postgres").option("password", "postgres")
            .option("driver", "org.postgresql.Driver").load())


# ---------- 1. Источник: 60 пользователей, 30 товаров, 3 категории ----------
pg_run("postgres", ["DROP DATABASE IF EXISTS ch09 WITH (FORCE)", "CREATE DATABASE ch09"])
rng = random.Random(9)
items = [(5001 + i, f"item-{i:02d}", i // 10) for i in range(30)]
views, buys = [], []
for u in range(60):
    uid, group = 1001 + u, u % 3
    for _ in range(14):
        cat = group if rng.random() < 0.85 else rng.randrange(3)
        views.append((uid, 5001 + cat * 10 + rng.randrange(10)))
    for _ in range(3):
        buys.append((uid, 5001 + group * 10 + rng.randrange(10)))
spark.createDataFrame(items, "item_id INT, name STRING, category INT").write.jdbc(f"{PG}/ch09", "items", "overwrite", PROPS)
spark.createDataFrame(views, "user_id INT, item_id INT").write.jdbc(f"{PG}/ch09", "pageviews", "overwrite", PROPS)
spark.createDataFrame(buys, "user_id INT, item_id INT").write.jdbc(f"{PG}/ch09", "purchases", "overwrite", PROPS)

# ---------- 2. Признаки: просмотры + покупки -> interaction_score -> индексы -> gold ----------
pageviews = spark.read.jdbc(f"{PG}/ch09", "pageviews", properties=PROPS)
purchases = spark.read.jdbc(f"{PG}/ch09", "purchases", properties=PROPS)

view_counts = pageviews.groupBy("user_id", "item_id").agg(count("*").alias("view_count"))
purchase_counts = purchases.groupBy("user_id", "item_id").agg(count("*").alias("purchase_count"))
interactions = (
    view_counts.join(purchase_counts, on=["user_id", "item_id"], how="outer")
    .withColumn("view_count", coalesce(col("view_count"), lit(0)))
    .withColumn("purchase_count", coalesce(col("purchase_count"), lit(0)))
    .withColumn("interaction_score", col("view_count") * lit(1.0) + col("purchase_count") * lit(3.0))
)
print("пар пользователь-товар:", interactions.count())

user_model = StringIndexer(inputCol="user_id", outputCol="user_idx", handleInvalid="skip").fit(interactions)
interactions = user_model.transform(interactions)
item_model = StringIndexer(inputCol="item_id", outputCol="item_idx", handleInvalid="skip").fit(interactions)
interactions = item_model.transform(interactions)
user_labels, item_labels = user_model.labels, item_model.labels  # idx -> настоящий id (строка)

final_df = interactions.select(
    col("user_idx").cast("int").alias("user_id"),
    col("item_idx").cast("int").alias("item_id"),
    col("interaction_score").cast("float"),
    lit("composite").alias("interaction_type"),
    current_timestamp().alias("feature_ts"),
    lit(FEATURE_VERSION).alias("feature_version"),
)
spark.sql("CREATE NAMESPACE IF NOT EXISTS lake.gold")
spark.sql("""CREATE TABLE lake.gold.als_training_input (
  user_id INT, item_id INT, interaction_score FLOAT, interaction_type STRING,
  feature_ts TIMESTAMP, feature_version STRING) USING iceberg""")
final_df.write.format("iceberg").mode("overwrite").save("lake.gold.als_training_input")
print("строк в gold.als_training_input:", spark.table("lake.gold.als_training_input").count())

# ---------- 3. Обучение ALS ----------
als_input = (spark.read.format("iceberg").load("lake.gold.als_training_input")
             .filter(f"feature_version = '{FEATURE_VERSION}'")
             .select("user_id", "item_id", "interaction_score"))
als = ALS(maxIter=10, regParam=0.1, userCol="user_id", itemCol="item_id", ratingCol="interaction_score",
          implicitPrefs=True, coldStartStrategy="drop", seed=9)
model = als.fit(als_input)
user_recs = model.recommendForAllUsers(TOP_N)
enriched = (user_recs.selectExpr("user_id", "explode(recommendations) as rec")
            .select(col("user_id"), col("rec.item_id"), col("rec.rating").alias("score"))
            .withColumn("generated_at", current_timestamp()).withColumn("model_version", lit(FEATURE_VERSION)))

# ---------- 4. Запись в Postgres: что делает overwrite с первичным ключом ----------
DDL = ["DROP TABLE IF EXISTS user_recommendations",
       """CREATE TABLE user_recommendations (user_id INT, item_id INT, score FLOAT, model_version TEXT,
          generated_at TIMESTAMP, PRIMARY KEY (user_id, item_id))"""]
PK = ("SELECT count(*) AS n FROM pg_constraint "
      "WHERE conrelid = 'user_recommendations'::regclass AND contype = 'p'")
pg_run("ch09", DDL)
enriched.write.jdbc(f"{PG}/ch09", "user_recommendations", "overwrite", PROPS)
print("первичных ключей после overwrite:", pg_read_query(PK).first()["n"])
pg_run("ch09", DDL)
enriched.write.option("truncate", "true").jdbc(f"{PG}/ch09", "user_recommendations", "overwrite", PROPS)
print("первичных ключей после overwrite + truncate:", pg_read_query(PK).first()["n"])

# Словари индексов: в gold лежат индексы, а не настоящие id
spark.createDataFrame([(i, int(v)) for i, v in enumerate(user_labels)], "user_idx INT, user_id INT") \
    .write.jdbc(f"{PG}/ch09", "user_index", "overwrite", PROPS)
spark.createDataFrame([(i, int(v)) for i, v in enumerate(item_labels)], "item_idx INT, item_id INT") \
    .write.jdbc(f"{PG}/ch09", "item_index", "overwrite", PROPS)

# ---------- 5. Проверка качества ----------
recs = [(int(user_labels[r["user_id"]]), int(item_labels[r["item_id"]])) for r in enriched.collect()]
seen = {(r["user_id"], r["item_id"]) for r in spark.read.jdbc(f"{PG}/ch09", "pageviews", properties=PROPS).distinct().collect()}
seen |= {(r["user_id"], r["item_id"]) for r in spark.read.jdbc(f"{PG}/ch09", "purchases", properties=PROPS).distinct().collect()}
own = sum(1 for u, i in recs if (i - 5001) // 10 == (u - 1001) % 3)
old = sum(1 for p in recs if p in seen)
print("пользователей с рекомендациями:", len({u for u, _ in recs}), "из 60")
print(f"рекомендаций всего: {len(recs)}, из своей категории: {own}, уже виденных: {old}")
print("пользователь 1001:", sorted(i for u, i in recs if u == 1001))
spark.stop()
