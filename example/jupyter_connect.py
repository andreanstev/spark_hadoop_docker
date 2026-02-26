from pyspark.sql import SparkSession
import os

# Set HADOOP_USER_NAME to root to avoid permission issues in local dev
os.environ['HADOOP_USER_NAME'] = 'root'

# Configuration for Remote Spark Session
# -------------------------------------
# Note: Ensure you have added the following to your C:\Windows\System32\drivers\etc\hosts:
# 127.0.0.1 spark-master
# 127.0.0.1 namenode
# 127.0.0.1 datanode

ICEBERG_VERSION = "1.4.3"
DELTA_VERSION = "2.0.0"

spark = SparkSession.builder \
    .appName("RemoteJupyterConnect") \
    .master("spark://spark-master:7077") \
    .config("spark.driver.host", "host.docker.internal") \
    .config("spark.driver.bindAddress", "0.0.0.0") \
    .config("pyspark.python", "python3") \
    .config("spark.jars.packages", f"org.apache.iceberg:iceberg-spark-runtime-3.2_2.12:{ICEBERG_VERSION},io.delta:delta-core_2.12:{DELTA_VERSION}") \
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension,org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions") \
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
    .config("spark.sql.catalog.iceberg", "org.apache.iceberg.spark.SparkCatalog") \
    .config("spark.sql.catalog.iceberg.type", "hadoop") \
    .config("spark.sql.catalog.iceberg.warehouse", "hdfs://namenode:9000/iceberg/warehouse") \
    .config("spark.hadoop.dfs.client.use.datanode.hostname", "true") \
    .getOrCreate()

# Test connectivity
print("Spark Session Created Successfully!")
print(f"Master: {spark.sparkContext.master}")

# Test HDFS connectivity
df = spark.read.text("hdfs://namenode:9000/")
df.show()
