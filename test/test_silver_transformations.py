import pytest
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, row_number, upper, trim
from pyspark.sql.window import Window

@pytest.fixture(scope="session")
def spark():
    return SparkSession.builder.master("local[1]").appName("UnitTests").getOrCreate()

def test_deduplication_keeps_latest_record(spark):
    data = [
        ("TXN-1", "ACC-1", 100.0, "inr", "pending", "2026-01-01 10:00:00"),
        ("TXN-1", "ACC-1", 100.0, "INR", "completed", "2026-01-01 12:00:00"),
    ]
    cols = ["TransactionID", "AccountID", "Amount", "Currency", "Status", "UpdatedAt"]
    df = spark.createDataFrame(data, cols)

    window_spec = Window.partitionBy("TransactionID").orderBy(col("UpdatedAt").desc())
    result = (df.withColumn("Currency", upper(trim(col("Currency"))))
                .withColumn("Status", upper(trim(col("Status"))))
                .withColumn("rn", row_number().over(window_spec))
                .filter(col("rn") == 1)
                .drop("rn")
                .collect())

    assert len(result) == 1
    assert result[0]["Status"] == "COMPLETED"
