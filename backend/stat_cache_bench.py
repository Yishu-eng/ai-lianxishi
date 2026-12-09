# -*- coding: utf-8 -*-
"""统计接口缓存压测：对比冷缓存（清缓存后首次查询）与热缓存（连续命中）的响应时间。
运行前确保后端8080与Redis已启动。结果写入 evidence/week3/缓存压测记录.json。
"""
import json
import urllib.request
import time
import os
from datetime import datetime

BASE = "http://127.0.0.1:8080/api"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "evidence", "week3", "缓存压测记录.json")
PATHS = ["overview", "difficulty-analysis", "type-analysis", "weak-knowledge", "knowledge-mastery"]


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    h = {"Content-Type": "application/json; charset=utf-8"} if data else {}
    if token:
        h["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def measure(path, token, n=30):
    times = []
    for _ in range(n):
        s = time.perf_counter()
        call("GET", "/stat/" + path, token=token)
        times.append((time.perf_counter() - s) * 1000)
    return round(sum(times) / len(times), 2), round(min(times), 2), round(max(times), 2)


def main():
    token = call("POST", "/auth/login", {"username": "teacher", "password": "123456"})["data"]["token"]
    print("===== 清除统计缓存 =====")
    r = call("POST", "/stat/refresh", token=token)
    print("清除缓存条数:", r.get("data"))

    print("\n===== 冷缓存（每次清缓存后首次查询，20次取平均）=====")
    cold = {}
    for p in PATHS:
        vals = []
        for _ in range(20):
            call("POST", "/stat/refresh", token=token)   # 每次查前清缓存，强制回源
            s = time.perf_counter()
            call("GET", "/stat/" + p, token=token)
            vals.append((time.perf_counter() - s) * 1000)
        cold[p] = round(sum(vals) / len(vals), 2)
        print("%-22s 冷缓存平均 %7.2f ms" % (p, cold[p]))

    print("\n===== 热缓存（连续命中30次取平均）=====")
    hot = {}
    for p in PATHS:
        avg, mn, mx = measure(p, token, 30)
        hot[p] = avg
        print("%-22s 热缓存平均 %7.2f ms (最小 %.2f 最大 %.2f)" % (p, avg, mn, mx))

    report = {"runAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
              "dataScale": "50道真题 48条作答记录 11条已交卷考试",
              "method": "冷缓存=每次查询前清缓存强制回源20次取平均；热缓存=连续命中30次取平均；Python perf_counter端到端计时",
              "results": []}
    print("\n===== 优化效果 =====")
    for p in PATHS:
        c, h = cold[p], hot[p]
        pct = round((c - h) / c * 100, 1) if c > 0 else 0
        speed = round(c / h, 1) if h > 0 else 0
        report["results"].append({"path": p, "coldMs": c, "hotMs": h,
                                  "improvementPct": pct, "speedup": speed})
        print("%-22s %.2f -> %.2f ms  提升 %.1f%%  (%.1f倍)" % (p, c, h, pct, speed))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("\n压测记录已写入", OUT)


if __name__ == "__main__":
    main()
