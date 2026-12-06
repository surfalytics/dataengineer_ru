# не запускается: нужен аккаунт AWS (S3, Lambda, Glue) и слой AWS SDK for pandas
import awswrangler as wr
from urllib.parse import unquote_plus


def lambda_handler(event, context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        key_list = key.split("/")
        db_name, table_name = key_list[-3], key_list[-2]
        input_df = wr.s3.read_csv([f"s3://{bucket}/{key}"])
        if db_name not in wr.catalog.databases().values:
            wr.catalog.create_database(db_name)
        return wr.s3.to_parquet(
            df=input_df,
            path=f"s3://dataeng-clean-zone-INITIALS/{db_name}/{table_name}",
            dataset=True, database=db_name, table=table_name, mode="append")
