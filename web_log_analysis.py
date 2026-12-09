from pyspark.sql import SparkSession
from pyspark.sql import functions as F
import csv

spark = SparkSession.builder \
    .master("local[*]") \
    .appName("WebLogAnalysis") \
    .getOrCreate()

# 读取HDFS日志
log_rdd = spark.sparkContext.textFile("hdfs://localhost:9000/data/logs/access.log")

def parse_log(line):
    try:
        parts = line.split()
        ip = parts[0]
        time_str = parts[3]
        url = parts[6]       # 高级要求新增：取出访问链接
        status_code = parts[8]
        hour = time_str.split(":")[1]
        return (ip, time_str, hour, status_code, url)
    except Exception:
        return None

parsed = log_rdd.map(parse_log).filter(lambda x: x is not None)
clean_df = parsed.toDF(["ip", "access_time_raw", "hour", "status_code", "url"])

# ---------------------- 基础要求部分（保留不变） ----------------------
# 1. 状态码统计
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

# 2. 按小时访问量统计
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

# ---------------------- 高级要求新增：基于物品协同过滤推荐 ----------------------
# 同一个IP多次访问同一个页面只保留一次
user_item_df = clean_df.select("ip", "url").distinct()

# 自连接，找出同一用户同时访问的页面对，避免 A==A
item_pair_df = user_item_df.alias("u1") \
    .join(user_item_df.alias("u2"), F.col("u1.ip") == F.col("u2.ip")) \
    .filter(F.col("u1.url") < F.col("u2.url")) \
    .select(F.col("u1.url").alias("itemA"), F.col("u2.url").alias("itemB"))

# 统计页面共现次数
co_occur_df = item_pair_df.groupBy("itemA", "itemB").agg(F.count("*").alias("co_cnt"))
print("===== 页面共现表（推荐使用） =====")
co_occur_df.show(20)

# 输出共现表
co_rows = co_occur_df.collect()
with open("item_cooccur.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["itemA", "itemB", "co_cnt"])
    for r in co_rows:
        w.writerow([r["itemA"], r["itemB"], r["co_cnt"]])

spark.stop()
print("输出文件：status_result.csv、hour_visit.csv、item_cooccur.csv")


