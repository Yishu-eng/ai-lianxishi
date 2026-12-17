# -*- coding: utf-8 -*-
"""第四周第三天真实功能测试（2026-12-17）。
覆盖：真题第七批数量与分布、错题本五接口回归、错题本分页参数兜底、
统计接口回归、权限隔离。全部基于本机后端 8080 真实数据，不造分。
结果落盘到 evidence/week4/第四周测试记录_1217.json。
"""
import json
import urllib.request
import urllib.parse
import urllib.error
import os

BASE = "http://127.0.0.1:8080/api"
RESULTS = []


def request(path, data=None, token=None):
    """发起请求，返回 (HTTP状态码, 响应JSON或None)。path 中含中文的查询值需预先编码。"""
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = token
    body = json.dumps(data, ensure_ascii=False).encode("utf-8") if data is not None else None
    req = urllib.request.Request(
        BASE + path, data=body, headers=headers,
        method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None


def login(username, password="123456"):
    _, r = request("/auth/login", {"username": username, "password": password})
    return (r or {}).get("data", {}).get("token")


def check(cid, name, expected, actual, ok):
    RESULTS.append({"id": cid, "name": name, "expected": expected,
                    "actual": actual, "result": "通过" if ok else "失败"})
    print(f"  {cid} {name}: {actual} [{'通过' if ok else '失败'}]")


def count_true_questions(token):
    """分页拉全量题目，统计标题含【真题】的数量及各题型难度格。"""
    titles = []
    page = 1
    while True:
        _, r = request(f"/question/list?pageNum={page}&pageSize=100", token=token)
        data = (r or {}).get("data") or {}
        for rec in data.get("records") or []:
            titles.append((rec.get("title", ""), rec.get("type"), rec.get("difficulty")))
        if page >= (data.get("pages") or 1):
            break
        page += 1
    real = [t for t in titles if "真题" in t[0]]
    grid = {}
    for _, typ, diff in real:
        grid[f"{typ}-{diff}"] = grid.get(f"{typ}-{diff}", 0) + 1
    return len(titles), len(real), grid


def main():
    print("=== 第四周第三天真实功能测试 2026-12-17 ===")
    teacher = login("teacher")
    student = login("student")
    check("W4C-01", "教师登录", "拿到token", "有" if teacher else "无", bool(teacher))
    check("W4C-02", "学生登录", "拿到token", "有" if student else "无", bool(student))

    # ---- 题库第七批 ----
    total, real, grid = count_true_questions(teacher)
    check("W4C-03", "题库总量（第七批后）", ">=175", total, total >= 175)
    check("W4C-04", "真题总量（第七批后）", ">=160", real, real >= 160)
    for cid, gk, label, threshold in [
        ("W4C-05", "2-2", "多选中等", 12),
        ("W4C-06", "3-2", "判断中等", 12),
        ("W4C-07", "3-3", "判断困难", 11),
        ("W4C-08", "4-1", "简答简单", 11),
        ("W4C-09", "4-2", "简答中等", 12),
    ]:
        v = grid.get(gk, 0)
        check(cid, f"{label}题数（补齐薄弱格）", f">={threshold}", v, v >= threshold)

    # ---- 错题本五接口（索引优化后回归）----
    s = urllib.parse.quote("演示考生")
    st, r = request(f"/wrong-book/questions?studentName={s}&pageNum=1&pageSize=10", token=teacher)
    pg = (r or {}).get("data") or {}
    check("W4C-10", "错题本分页-结构", "含records/total",
          ",".join(pg.keys()), "records" in pg and "total" in pg)
    check("W4C-11", "错题本分页-总条数", ">=2", pg.get("total"), (pg.get("total") or 0) >= 2)

    st, r = request(f"/wrong-book/summary?studentName={s}", token=teacher)
    sm = (r or {}).get("data") or {}
    check("W4C-12", "错题本概览-字段数", ">=7", len(sm), len(sm) >= 7)
    check("W4C-13", "错题本概览-已掌握+未掌握=总数",
          str(sm.get("total")), f"{sm.get('mastered')}+{sm.get('unmastered')}",
          (sm.get("mastered", 0) or 0) + (sm.get("unmastered", 0) or 0) == sm.get("total", -1))

    st, r = request(f"/wrong-book/distribution?studentName={s}", token=teacher)
    check("W4C-14", "错题知识点分布", "非空列表", f"{len((r or {}).get('data') or [])}条",
          st == 200 and len((r or {}).get("data") or []) > 0)
    st, r = request(f"/wrong-book/priority?studentName={s}&limit=5", token=teacher)
    check("W4C-15", "复习优先级清单", "<=5条", f"{len((r or {}).get('data') or [])}条",
          st == 200 and len((r or {}).get("data") or []) <= 5)

    # ---- 参数边界 ----
    st, r = request("/wrong-book/questions?pageNum=0&pageSize=999", token=teacher)
    size = ((r or {}).get("data") or {}).get("size")
    check("W4C-16", "分页参数兜底（pageSize封顶100）", "<=100", size, size is not None and size <= 100)

    # ---- 统计接口回归 ----
    stat_paths = [
        "/stat/knowledge-distribution", "/stat/wrong-distribution",
        "/stat/knowledge-mastery", "/stat/hot-questions?limit=10",
        "/stat/ranking?limit=10", "/stat/overview", "/stat/score-trend",
        "/stat/difficulty-analysis", "/stat/type-analysis",
        "/stat/weak-knowledge", "/stat/mastery-trend",
    ]
    for i, p in enumerate(stat_paths, start=17):
        st, r = request(p, token=teacher)
        ok = st == 200 and (r or {}).get("code") == 200 and (r or {}).get("data") is not None
        check(f"W4C-{i:02d}", f"统计回归 {p.split('?')[0].split('/')[-1]}",
              "code=200且非空", f"HTTP{st}", ok)

    # ---- 权限隔离 ----
    st, _ = request("/stat/refresh", {}, token=student)
    check("W4C-28", "学生刷新统计被拒", "HTTP 401", st, st == 401)
    st, _ = request("/wrong-book/summary")
    check("W4C-29", "错题本未登录被拒", "HTTP 401", st, st == 401)
    st, _ = request("/stat/overview", token=teacher)
    check("W4C-30", "教师统计总览可访问", "HTTP 200", st, st == 200)

    print("\n" + "=" * 50)
    passed = sum(1 for x in RESULTS if x["result"] == "通过")
    print(f"结果: {passed}/{len(RESULTS)} 通过")
    out = {"date": "2026-12-17", "total": len(RESULTS), "passed": passed, "cases": RESULTS}
    path = os.path.join(os.path.dirname(__file__), "..", "evidence", "week4", "第四周测试记录_1217.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("已写入", os.path.normpath(path))
    failed = [x["id"] for x in RESULTS if x["result"] != "通过"]
    if failed:
        print("失败用例:", failed)


if __name__ == "__main__":
    main()
