from pyspark.sql import SparkSession
from pyspark.sql.functions import regexp_extract, col, count, desc

# 1. 创建spark会话
spark = SparkSession.builder \
    .appName("WebLogAnalysis") \
    .getOrCreate()

# 读取HDFS上的日志文件
log_path = "hdfs://localhost:9000/data/logs/access.log"
raw_df = spark.read.text(log_path)

# 正则匹配我们生成的日志格式
pattern = r'(\d+\.\d+\.\d+\.\d+) - - \[(.*?)\] "GET (.*?) HTTP/1.1" (\d+) \d+ "(.*?)"'

parsed_df = raw_df.select(
    regexp_extract(col("value"), pattern, 1).alias("ip"),
    regexp_extract(col("value"), pattern, 2).alias("time_str"),
    regexp_extract(col("value"), pattern, 3).alias("url"),
    regexp_extract(col("value"), pattern, 4).alias("status_code"),
    regexp_extract(col("value"), pattern, 5).alias("browser")
)

# ✅ 修正：每个条件包括号
clean_df = parsed_df.filter(
    (col("ip") != "") &
    (col("time_str") != "") &
    (col("url") != "") &
    (col("status_code") != "")
)

# 保存清洗后的干净数据到HDFS
clean_df.write.mode("overwrite").csv("hdfs://localhost:9000/data/logs/clean_log")

print("===== 访问量最高IP TOP10 =====")
clean_df.groupBy("ip").agg(count("*").alias("visit_cnt")) \
    .orderBy(desc("visit_cnt")).limit(10).show()

print("===== 各个页面访问统计 =====")
clean_df.groupBy("url").agg(count("*").alias("visit_cnt")) \
    .orderBy(desc("visit_cnt")).show()

print("===== HTTP状态码统计 =====")
clean_df.groupBy("status_code").agg(count("*").alias("cnt")).show()

spark.stop()
