import random

ips = ["192.168.1.{}".format(i) for i in range(1, 200)]
urls = ["/index.html","/news.html","/product.html","/about.html","/login.html"]
agents = ["Chrome","Firefox","Edge","Safari"]
status_codes = [200,200,200,404,500]

with open("access.log","w",encoding="utf-8") as f:
    for _ in range(80000):
        ip = random.choice(ips)
        url = random.choice(urls)
        agent = random.choice(agents)
        code = random.choice(status_codes)
        hour = random.randint(0,23)
        f.write(f'{ip} - - [09/Dec/2026:{hour}:{random.randint(0,59)}:{random.randint(0,59)} +0800] "GET {url} HTTP/1.1" {code} 1234 "{agent}"\n')
print("模拟日志 access.log 生成完成")
