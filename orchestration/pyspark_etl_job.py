from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as _sum, countDistinct, avg, datediff, when

def run_spark_etl():
    spark = SparkSession.builder \
        .appName("OlistRetailBigDataETL") \
        .config("spark.sql.shuffle.partitions", "8") \
        .getOrCreate()

    orders_df = spark.read.csv("data/raw/olist_orders_dataset.csv", header=True, inferSchema=True)
    items_df = spark.read.csv("data/raw/olist_order_items_dataset.csv", header=True, inferSchema=True)

    delivered_orders = orders_df.filter(col("order_status") == "delivered") \
        .withColumn("delivery_delay_days", datediff(col("order_delivered_customer_date"), col("order_estimated_delivery_date"))) \
        .withColumn("is_late", when(col("delivery_delay_days") > 0, 1).otherwise(0))

    order_summary = delivered_orders.join(items_df, on="order_id", how="inner") \
        .groupBy("order_status") \
        .agg(
            countDistinct("order_id").alias("total_orders"),
            _sum("price").alias("total_gmv"),
            _sum("freight_value").alias("total_freight"),
            avg("is_late").alias("late_delivery_rate")
        )

    order_summary.show()
    spark.stop()

if __name__ == "__main__":
    run_spark_etl()
