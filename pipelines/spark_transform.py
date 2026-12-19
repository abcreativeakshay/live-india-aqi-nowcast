"""Spark batch transform over the lakehouse (Big Data layer).

Reads partitioned Parquet, computes per-city daily aggregates and
rolling 24h PM2.5 means, writes a curated table. Runs locally with
`pip install pyspark` or on Databricks/EMR unchanged except paths.

Usage: python -m pipelines.spark_transform
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    from pyspark.sql import SparkSession, Window
    from pyspark.sql import functions as F

    spark = (SparkSession.builder.appName("india-aqi-transform")
             .master("local[*]").getOrCreate())
    raw = spark.read.parquet(str(ROOT / "data" / "lakehouse"))

    daily = (raw.withColumn("date", F.to_date("time"))
             .groupBy("date", "city")
             .agg(F.avg("pm2_5").alias("pm25_avg"),
                  F.max("pm2_5").alias("pm25_max"),
                  F.avg("pm10").alias("pm10_avg"),
                  F.avg("aqi").alias("aqi_avg"),
                  F.max("aqi").alias("aqi_max"),
                  F.count("*").alias("hours")))
    daily.write.mode("overwrite").partitionBy("date").parquet(
        str(ROOT / "data" / "curated" / "daily_city_aqi"))

    window = Window.partitionBy("city").orderBy("time").rowsBetween(-23, 0)
    rolling = raw.withColumn("pm25_rolling_24h", F.avg("pm2_5").over(window))
    rolling.write.mode("overwrite").partitionBy("city").parquet(
        str(ROOT / "data" / "curated" / "hourly_rolling"))

    daily.orderBy(F.desc("date"), F.desc("aqi_avg")).show(20)
    spark.stop()


if __name__ == "__main__":
    main()
