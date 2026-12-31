from pyspark import pipelines as dp
from pyspark.sql import functions as F

CATALOG = "workspace"
SCHEMA = "default"


@dp.table(name="bronze_orders")
def bronze_orders():
    return spark.read.table(f"{CATALOG}.{SCHEMA}.raw_orders")


@dp.table(name="silver_orders")
@dp.expect_or_drop("valid_order_id", "order_id IS NOT NULL")
@dp.expect_or_drop("positive_amount", "amount > 0")
def silver_orders():
    return (
        dp.read("bronze_orders")
        # .dropDuplicates(["order_id"])
        .select(
            "order_id",
            "order_date",
            "customer_id",
            F.col("amount").cast("double").alias("amount"),
            "status",
        )
    )
