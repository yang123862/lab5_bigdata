import csv

# 加载共现表
co_data = []
with open("item_cooccur.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        co_data.append(row)

def get_recommend(target_url):
    rec = {}
    for line in co_data:
        a, b, cnt = line["itemA"], line["itemB"], int(line["co_cnt"])
        if a == target_url:
            rec[b] = cnt
        elif b == target_url:
            rec[a] = cnt
    # 按共现次数降序排序
    sort_rec = sorted(rec.items(), key=lambda x: x[1], reverse=True)
    return sort_rec

if __name__ == "__main__":
    target = "/index.html"  # 改成你日志里真实存在的页面
    res = get_recommend(target)
    print(f"访问 {target} 推荐页面：")
    for page, count in res:
        print(f"{page}  共同访问次数：{count}")
