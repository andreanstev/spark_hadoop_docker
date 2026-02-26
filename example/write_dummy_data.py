import os
from dotenv import load_dotenv

load_dotenv()
os.environ["SPARK_HOME"] = "D:\\spark\\spark-3.2.3-bin-hadoop3.2"
os.environ["JAVA_HOME"] = "C:\\Program Files\\Java\\jdk-11"
os.environ["PATH"] = os.environ["JAVA_HOME"] + "\\bin;" + os.environ["PATH"]
os.environ['HADOOP_USER_NAME'] = 'root'

from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("RemoteJupyterConnect") \
    .master("spark://spark-master:7077") \
    .config("spark.driver.host", "host.docker.internal") \
    .config("spark.driver.bindAddress", "0.0.0.0") \
    .config("spark.pyspark.python", "python3") \
    .config("spark.pyspark.driver.python", "python3") \
    .config("spark.executor.instances", "1") \
    .config("spark.executor.cores", "2") \
    .config("spark.executor.memory", "4g") \
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension,org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions") \
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
    .config("spark.sql.catalog.iceberg", "org.apache.iceberg.spark.SparkCatalog") \
    .config("spark.sql.catalog.iceberg.type", "hadoop") \
    .config("spark.sql.catalog.iceberg.warehouse", "hdfs://namenode:9000/user/hadoop/warehouse") \
    .config("spark.hadoop.dfs.client.use.datanode.hostname", "true") \
    .config("spark.sql.catalog.hadoop_cat", "org.apache.iceberg.spark.SparkCatalog") \
    .config("spark.sql.catalog.hadoop_cat.type", "hadoop") \
    .config("spark.sql.catalog.hadoop_cat.warehouse", "hdfs://namenode:9000/user/hadoop/warehouse") \
    .getOrCreate()

# Test connectivity
print("Spark Session Created Successfully!")
print(f"Master: {spark.sparkContext.master}")

# Test HDFS connectivity (uncomment to test)
df = spark.read.text("hdfs://namenode:9000/")
df.show()

# spark.stop()

# ----------------------------
# 1. Create dummy dataframe
# ----------------------------
data = [
    (1, "Alice", 25),
    (2, "Bob", 30),
    (3, "Cathy", 29),
    (4, "David", 35)
]

columns = ["id", "name", "age"]

df = spark.createDataFrame(data, columns)

df.show()

# ----------------------------
# 2. Write to HDFS as parquet
# ----------------------------
hdfs_path = "hdfs://namenode:9000/user/hadoop/dummy_parquet"

df.write \
  .mode("overwrite") \
  .parquet(hdfs_path)

print("✅ Data written to:", hdfs_path)

# ----------------------------
# 3. Read HDFS
# ----------------------------
df_read = spark.read.parquet(hdfs_path)

df_read.show()
df_read.printSchema()

# DELTA LAKE
data = [(1, "Alice", 25), (2, "Bob", 30)]
cols = ["id", "name", "age"]

df = spark.createDataFrame(data, cols)

path = "hdfs://namenode:9000/user/hadoop/delta_people"

df.write.format("delta").mode("overwrite").save(path)

df_delta = spark.read.format("delta").load(path)
df_delta.show()

from delta.tables import DeltaTable

delta_table = DeltaTable.forPath(spark, path)

updates = spark.createDataFrame([(1, "Alice", 26)], cols)

(
    delta_table.alias("t")
    .merge(updates.alias("s"), "t.id = s.id")
    .whenMatchedUpdateAll()
    .whenNotMatchedInsertAll()
    .execute()
)

df_delta = spark.read.format("delta").load(path)
df_delta.show()

# ICEBERG
spark.sql("""
CREATE TABLE hadoop_cat.db.people (
    id INT,
    name STRING,
    age INT
)
USING iceberg
""")

data = [
    (1, "Alice", 25),
    (2, "Bob", 30),
    (3, "Cathy", 29),
    (4, "David", 35)
]

columns = ["id", "name", "age"]

df = spark.createDataFrame(data, columns)

df.show()

df.writeTo("hadoop_cat.db.people").append()

df_read = spark.read.table("hadoop_cat.db.people")
df_read.show()