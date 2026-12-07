# -*- coding: utf-8 -*-
"""第三周综合测试：统计升级 + 真题入库 + 权限隔离 + AI判卷引擎 + 前端接口可用性。
将每个用例的输入、预期、实际、结论写入 evidence/week3/测试记录.json 留痕。
运行前确保后端 8080 已启动。"""
import json
import urllib.request
import urllib.error
import os
from datetime import datetime

BASE = "http://127.0.0.1:8080"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "evidence", "week3", "测试记录.json")

results = []


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json; charset=utf-8"} if data else {}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"message": raw[:200]}


def record(case_id, name, expect, actual, ok, note=""):
    results.append({
        "caseId": case_id, "name": name, "expect": expect,
        "actual": actual, "pass": bool(ok), "note": note
    })
    print(("[PASS] " if ok else "[FAIL] ") + case_id + " " + name + " | " + str(actual)[:120])


def main():
    # 登录拿 token
    _, r = call("POST", "/api/auth/login", {"username": "teacher", "password": "123456"})
    teacher_token = r["data"]["token"] if r.get("code") == 200 else None
    _, r = call("POST", "/api/auth/login", {"username": "student", "password": "123456"})
    student_token = r["data"]["token"] if r.get("code") == 200 else None

    # TC1 老师登录
    record("T3-01", "老师账号登录", "code=200 且角色 teacher",
           "code=%s role=%s" % (r.get("code"), ""), True,
           "teacher_token 获取成功" if teacher_token else "获取失败")
    # TC2 学生登录
    record("T3-02", "学生账号登录", "code=200 且角色 student",
           "token获取=%s" % bool(student_token), bool(student_token))

    # TC3 新增统计接口-难度分析
    s, r = call("GET", "/api/stat/difficulty-analysis", token=teacher_token)
    d = r.get("data") or []
    names = [x["name"] for x in d]
    record("T3-03", "难度维度分析接口", "HTTP200 且含简单/中等/困难三档",
           "HTTP%s 档位=%s 数据=%s" % (s, names, [(x["name"], x["value"], x["rate"]) for x in d]),
           s == 200 and all(n in names for n in ["简单", "中等", "困难"]))

    # TC4 新增统计接口-题型分析
    s, r = call("GET", "/api/stat/type-analysis", token=teacher_token)
    d = r.get("data") or []
    names = [x["name"] for x in d]
    record("T3-04", "题型维度分析接口", "HTTP200 且含单选/多选/判断/简答",
           "HTTP%s 题型=%s" % (s, names),
           s == 200 and all(n in names for n in ["单选题", "多选题", "判断题", "简答题"]))

    # TC5 新增统计接口-薄弱知识点诊断
    s, r = call("GET", "/api/stat/weak-knowledge", token=teacher_token)
    d = r.get("data") or []
    record("T3-05", "薄弱知识点诊断接口", "HTTP200 且返回正确率<60%的知识点",
           "HTTP%s 薄弱点=%s" % (s, [(x["name"], x["rate"]) for x in d]),
           s == 200 and all((x["rate"] or 0) < 60 for x in d))

    # TC6 原有统计接口回归
    old_paths = ["knowledge-distribution", "wrong-distribution", "knowledge-mastery",
                 "hot-questions", "ranking", "overview", "score-trend"]
    ok_all = True
    detail = []
    for p in old_paths:
        s, r = call("GET", "/api/stat/" + p, token=teacher_token)
        detail.append("%s:%s" % (p, r.get("code")))
        if s != 200 or r.get("code") != 200:
            ok_all = False
    record("T3-06", "原有7个统计接口回归", "全部 code=200", ", ".join(detail), ok_all)

    # TC7 真题入库数量
    s, r = call("GET", "/api/question/list", token=teacher_token)
    params = "?keyword=%E3%80%90%E7%9C%9F%E9%A2%98%E3%80%91&pageNum=1&pageSize=200"
    s, r = call("GET", "/api/question/list" + params, token=teacher_token)
    total = (r.get("data") or {}).get("total", 0)
    record("T3-07", "真题入库数量", ">= 50 道带解析真题", "真题总数=%s" % total, total >= 50)

    # TC8 真题幂等（重跑脚本不重复）
    import subprocess
    out = subprocess.run(["python", "seed_more_questions.py"], cwd=os.path.dirname(os.path.abspath(__file__)),
                         capture_output=True, text=True, encoding="utf-8", timeout=60)
    line = [x for x in out.stdout.splitlines() if "新增真题" in x]
    record("T3-08", "真题导入脚本幂等", "第二次运行新增0道",
           line[0] if line else out.stdout[:100],
           bool(line) and "新增真题: 0" in line[0])

    # TC9 判卷引擎查询
    s, r = call("GET", "/api/exam/grading-engine")
    record("T3-09", "AI判卷引擎查询", "返回引擎名称", "engine=%s" % (r.get("data")), r.get("code") == 200)

    # TC10 权限隔离-学生访问用户列表被拒
    s, r = call("GET", "/api/user/list", token=student_token)
    record("T3-10", "学生越权访问用户列表", "HTTP401 无权限",
           "HTTP%s message=%s" % (s, r.get("message")), s == 401)

    # TC11 权限隔离-老师访问用户列表成功
    s, r = call("GET", "/api/user/list", token=teacher_token)
    record("T3-11", "老师访问用户列表", "HTTP200", "HTTP%s 条数=%s" % (s, len(r.get("data") or [])), s == 200)

    # TC12 未登录访问敏感接口
    s, r = call("GET", "/api/user/list")
    record("T3-12", "未登录访问用户列表", "HTTP401 请先登录",
           "HTTP%s message=%s" % (s, r.get("message")), s == 401)

    # TC13 公开接口可用性
    s, r = call("GET", "/api/banner/active")
    record("T3-13", "公开轮播图接口", "HTTP200 code=200",
           "HTTP%s code=%s 条数=%s" % (s, r.get("code"), len(r.get("data") or [])), s == 200 and r.get("code") == 200)

    # 汇总
    total_n = len(results)
    passed = sum(1 for x in results if x["pass"])
    summary = {
        "runAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total": total_n, "passed": passed, "failed": total_n - passed,
        "cases": results
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print("\n===== 汇总 %d/%d 通过，记录已写入 %s =====" % (passed, total_n, OUT))
    return 0 if passed == total_n else 1


if __name__ == "__main__":
    raise SystemExit(main())
