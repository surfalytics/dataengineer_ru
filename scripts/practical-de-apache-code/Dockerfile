# Образ для Spark-примеров конспекта Practical Data Engineering with Apache Projects.
# Python 3.12 + Java 17 + PySpark 4.1.4 + Iceberg 1.12.0 (runtime для Spark 4.1) + JDBC-драйвер Postgres.
# Spark 4.3 ещё нет в Iceberg, поэтому здесь 4.1, а не образ learning-spark:4.3.0.
# Сборка: docker build -t practical-de-spark:4.1.4 scripts/practical-de-apache-code
FROM python:3.12-slim-bookworm
RUN apt-get update \
 && apt-get install -y --no-install-recommends openjdk-17-jre-headless procps curl \
 && rm -rf /var/lib/apt/lists/*
COPY requirements-spark.txt /tmp/requirements-spark.txt
RUN pip install --no-cache-dir -r /tmp/requirements-spark.txt
RUN JARS="$(python3 -c 'import os, pyspark; print(os.path.join(os.path.dirname(pyspark.__file__), "jars"))')" \
 && curl -fsSL -o "$JARS/iceberg-spark-runtime-4.1_2.13-1.12.0.jar" \
    https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-spark-runtime-4.1_2.13/1.12.0/iceberg-spark-runtime-4.1_2.13-1.12.0.jar \
 && curl -fsSL -o "$JARS/postgresql-42.7.15.jar" \
    https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.15/postgresql-42.7.15.jar
ENV PYSPARK_PYTHON=python3
RUN useradd -m spark
USER spark
