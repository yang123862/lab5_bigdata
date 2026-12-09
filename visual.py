import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv

font_name = "WenQuanYi Zen Hei"

# 状态码图
status_code_list = []
cnt_list = []
with open("status_result.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        status_code_list.append(row["status_code"])
        cnt_list.append(int(row["cnt"]))

plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)
bars = plt.bar(status_code_list, cnt_list, color=["#2ecc71","#e74c3c","#f39c12"])
plt.xlabel("HTTP 状态码", fontname=font_name)
plt.ylabel("访问数量", fontname=font_name)
plt.title("HTTP 状态码分布统计", fontname=font_name)
for bar in bars:
    h = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, h + 600, str(h), ha="center")

# 24小时访问高峰图
hour_list = []
visit_list = []
with open("hour_visit.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        hour_list.append(int(row["hour"]))
        visit_list.append(int(row["visit_count"]))

plt.subplot(1, 2, 2)
plt.plot(hour_list, visit_list, marker="o", linewidth=2, color="#3498db")
plt.xlabel("时间（小时）", fontname=font_name)
plt.ylabel("访问次数", fontname=font_name)
plt.title("24 小时访问量分布", fontname=font_name)
plt.xticks(range(0,24,2))
plt.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("weblog_two_chart.png", dpi=300)
print("绘图完成：weblog_two_chart.png")

