import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

status = ["200", "404", "500"]
counts = [47950, 16019, 16031]

font_name = "WenQuanYi Zen Hei"

plt.figure(figsize=(8, 5))
bars = plt.bar(status, counts, color=["#2ecc71","#e74c3c","#f39c12"])

plt.xlabel("HTTP 状态码", fontname=font_name, fontsize=12)
plt.ylabel("访问数量", fontname=font_name, fontsize=12)
plt.title("HTTP 状态码分布统计", fontname=font_name, fontsize=14)

for bar in bars:
    h = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        h + 800,
        f"{h}",
        ha="center"
    )

plt.tight_layout()
plt.savefig("status_stat.png", dpi=300)
print("图片保存完成")
