def model(dbt, session):
    dbt.config(materialized='table')
    products = dbt.ref('stg_products')
    # relation DuckDB: project добавляет колонку, как withColumn в PySpark
    return products.project("*, round(price * 0.6, 2) as close_out_price")
