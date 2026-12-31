import pytest
from pyspark.pipelines.testing import TestPipeline, test_spark

test_pipeline = TestPipeline.active()

CATALOG = "workspace"
SCHEMA = "default"


def test_silver_orders_cleans_and_deduplicates(test_spark):
    # 1. Arrange: mock data with deliberate edge cases
    mock_rows = [
        ("O1", "2026-12-20", "C101", 100.00, "completed"),
        ("O2", "2026-12-21", "C102", 250.50, "completed"),
        ("O3", "2026-12-22", "C103", -50.00, "refund_error"),  # dropped: negative
        (None, "2026-12-23", "C104", 75.00, "completed"),      # dropped: null key
        ("O4", "2026-12-23", "C101", 0.00, "pending"),         # dropped: zero amount
        ("O5", "2026-12-24", "C105", 320.00, "completed"),
        ("O6", "2026-12-25", "C106", 149.99, "completed"),
        ("O2", "2026-12-21", "C102", 250.50, "completed"),     # dropped: duplicate
    ]
    mock_df = test_spark.createDataFrame(
        mock_rows,
        ["order_id", "order_date", "customer_id", "amount", "status"],
    )
    mock_df.write.saveAsTable(f"{CATALOG}.{SCHEMA}.raw_orders")

    # 2. Act: run only the tables under test in an isolated temp schema
    status = test_pipeline.run(
        test_spark,
        {f"{CATALOG}.{SCHEMA}.bronze_orders", f"{CATALOG}.{SCHEMA}.silver_orders"},
    )
    assert status.is_success

    # 3. Assert: verify clean rows and zero leaked bad data
    result = test_spark.read.table(f"{CATALOG}.{SCHEMA}.silver_orders")
    order_ids = {row.order_id for row in result.collect()}

    assert order_ids == {"O1", "O2", "O5", "O6"}
    assert result.count() == 4
