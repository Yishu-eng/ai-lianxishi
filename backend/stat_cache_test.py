# -*- coding: utf-8 -*-
"""统计缓存功能测试：命中一致性、手动刷新、权限隔离、数据完整性。
结果追加到 evidence/week3/缓存功能测试记录.json。运行前确保后端与Redis已启动。"""
import json
import urllib.request
import urllib.error
import os
from datetime import datetime

BASE = "http://127.0.0.1:8080/api"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "evidence", "week3", "缓存功能测试记录.json")
results = []


def call(path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    h = {"Content-Type": "application/json; charset=utf-8"} if data else {}
    if token:
        h["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, headers=h, method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"message": raw[:200]}


def record(cid, name, expect, actual, ok):
    results.append({"caseId": cid, "name": name, "expect": expect, "actual": str(actual)[:200], "pass": bool(ok)})
    print(("[PASS] " if ok else "[FAIL] ") + cid + " " + name + " | " + str(actual)[:100])


def main():
    _, t = call("/auth/login", {"username": "teacher", "password": "123456"})
    token = t["data"]["token"]
    _, s = call("/auth/login", {"username": "student", "password": "123456"})
    stoken = s["data"]["token"]

    paths = ["difficulty-analysis", "type-analysis", "weak-knowledge", "overview",
             "knowledge-distribution", "wrong-distribution", "knowledge-mastery",
             "hot-questions", "ranking", "score-trend"]

    # TC1 冷查询与热查询数据一致（缓存不改变结果）
    all_ok = True
    details = []
    for p in paths:
        call("/stat/refresh", {}, token)
        _, cold = call("/stat/" + p, token=token)
        _, hot1 = call("/stat/" + p, token=token)   # 命中缓存
        same = json.dumps(cold.get("data"), ensure_ascii=False, sort_keys=True) == \
               json.dumps(hot1.get("data"), ensure_ascii=False, sort_keys=True)
        details.append("%s:%s" % (p, "一致" if same else "不一致"))
        if not same:
            all_ok = False
    record("C3-01", "冷查询与缓存命中数据一致", "10个接口冷热数据完全一致", ", ".join(details), all_ok)

    # TC2 缓存中文完整性
    _, r = call("/stat/difficulty-analysis", token=token)
    names = [x["name"] for x in (r.get("data") or [])]
    record("C3-02", "缓存后中文名称完整", "含简单/中等/困难且无乱码", names,
           all(n in names for n in ["简单", "中等", "困难"]))

    # TC3 缓存数值类型正确
    _, r = call("/stat/overview", token=token)
    d = r.get("data") or {}
    types_ok = all(isinstance(d.get(k), int) for k in ["questionCount", "answerCount", "userCount"])
    record("C3-03", "缓存后数值类型正确", "总览数字字段为整数",
           {k: type(d.get(k)).__name__ for k in ["questionCount", "answerCount", "userCount"]}, types_ok)

    # TC4 老师刷新成功
    s, r = call("/stat/refresh", {}, token)
    record("C3-04", "老师手动刷新缓存", "HTTP200 返回清除条数", "HTTP%s 清除%s条" % (s, r.get("data")),
           s == 200 and isinstance(r.get("data"), int))

    # TC5 学生刷新被拒
    s, r = call("/stat/refresh", {}, stoken)
    record("C3-05", "学生刷新被拒", "HTTP401 无权限", "HTTP%s %s" % (s, r.get("message")), s == 401)

    summary = {"runAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
               "total": len(results), "passed": sum(1 for x in results if x["pass"]),
               "failed": sum(1 for x in results if not x["pass"]), "cases": results}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print("\n===== %d/%d 通过，记录已写入 %s =====" % (summary["passed"], summary["total"], OUT))
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
