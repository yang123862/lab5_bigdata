from pyspark.sql import SparkSession
from pyspark.sql import functions as F
import csv

spark = SparkSession.builder \
    .master("local[*]") \
    .appName("WebLogAnalysis") \
    .getOrCreate()

# 直接读取 HDFS 上的日志，不用下载到本地
log_rdd = spark.sparkContext.textFile("hdfs://localhost:9000/data/logs/access.log")

def parse_log(line):
    try:
        parts = line.split()
        ip = parts[0]
        time_str = parts[3]
        status_code = parts[8]
        hour = time_str.split(":")[1]
        return (ip, time_str, hour, status_code)
    except Exception:
        return None

parsed = log_rdd.map(parse_log).filter(lambda x: x is not None)
clean_df = parsed.toDF(["ip", "access_time_raw", "hour", "status_code"])

# 统计1：状态码
status_stat_df = clean_df.groupBy("status_code") \
    .agg(F.count("*").alias("cnt"))
print("===== 状态码统计 =====")
status_stat_df.show()

status_rows = status_stat_df.collect()
with open("status_result.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["status_code", "cnt"])
    for r in status_rows:
        w.writerow([r["status_code"], r["cnt"]])

# 统计2：按小时访问量
hour_stat_df = clean_df.groupBy("hour") \
    .agg(F.count("*").alias("visit_count")) \
    .orderBy("hour")
print("===== 小时访问量统计 =====")
hour_stat_df.show()

hour_rows = hour_stat_df.collect()
with open("hour_visit.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["hour", "visit_count"])
    for r in hour_rows:
        w.writerow([r["hour"], r["visit_count"]])

spark.stop()
print("统计结果导出完成：status_result.csv、hour_visit.csv")

