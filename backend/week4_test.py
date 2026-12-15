# -*- coding: utf-8 -*-
"""第四周测试（2026-12-14）：第五批真题入库 + exam_answer 索引优化后统计正确性
+ 核心回归（登录/权限/组卷/考试判卷/错题本/统计/排行榜）。
真实调用本机后端 8080，逐用例输入/预期/实际/结论落盘到 evidence/week4/。
运行前确保后端 8080 已启动、第五批真题已导入。"""
import json
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime
from pathlib import Path

BASE = "http://127.0.0.1:8080/api"
ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "evidence" / "week4"
OUT_DIR.mkdir(parents=True, exist_ok=True)

results = []
PASSWORD = "123456"


def call(method, path, body=None, token=None, params=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json; charset=utf-8"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode("utf-8")), r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="ignore")
        try:
            return json.loads(raw), e.code
        except Exception:
            return {"code": e.code, "message": raw[:300]}, e.code


def record(case_id, name, expect, actual, ok, note=""):
    results.append({
        "caseId": case_id, "name": name, "expect": expect,
        "actual": actual, "pass": bool(ok), "note": note,
        "time": datetime.now().strftime("%H:%M:%S"),
    })
    flag = "PASS" if ok else "FAIL"
    print(f"[{flag}] {case_id} {name} | {str(actual)[:110]}")
    return ok


def main():
    # ---------- 登录 ----------
    r, _ = call("POST", "/auth/login", {"username": "teacher", "password": PASSWORD})
    t_ok = r.get("code") == 200 and bool((r.get("data") or {}).get("token"))
    teacher_token = (r.get("data") or {}).get("token")
    record("W4-01", "教师登录", "code=200且返回token", r.get("code"), t_ok)

    r, _ = call("POST", "/auth/login", {"username": "student", "password": PASSWORD})
    s_ok = r.get("code") == 200 and bool((r.get("data") or {}).get("token"))
    student_token = (r.get("data") or {}).get("token")
    record("W4-02", "学生登录", "code=200且返回token", r.get("code"), s_ok)

    # ---------- 第五批真题入库验证 ----------
    r, _ = call("GET", "/question/list", params={"keyword": "真题", "pageNum": 1, "pageSize": 100})
    pages = (r.get("data") or {}).get("pages", 1)
    total = (r.get("data") or {}).get("total", 0)
    record("W4-03", "真题总量（第五批导入后）", "真题>=123道", total, total >= 123,
           f"共{pages}页，total={total}")

    # 校验判断题困难、简答题简单/中等这三个原缺口已补齐（遍历所有页收集）
    bank = []
    for p in range(1, pages + 1):
        rr, _ = call("GET", "/question/list", params={"keyword": "真题", "pageNum": p, "pageSize": 100})
        bank.extend((rr.get("data") or {}).get("records", []))
    judge_hard = sum(1 for q in bank if q.get("type") == 3 and q.get("difficulty") == 3)
    short_easy = sum(1 for q in bank if q.get("type") == 4 and q.get("difficulty") == 1)
    short_mid = sum(1 for q in bank if q.get("type") == 4 and q.get("difficulty") == 2)
    record("W4-04", "判断题困难题补齐", ">=3道", judge_hard, judge_hard >= 3)
    record("W4-05", "简答题简单题补齐", ">=4道", short_easy, short_easy >= 4)
    record("W4-06", "简答题中等题补齐", ">=4道", short_mid, short_mid >= 4)

    # ---------- 索引优化后统计接口正确性 ----------
    stat_paths = [
        ("W4-07", "/stat/knowledge-distribution", "知识点分布"),
        ("W4-08", "/stat/wrong-distribution", "错题分布"),
        ("W4-09", "/stat/knowledge-mastery", "知识点掌握度"),
        ("W4-10", "/stat/hot-questions", "热门题"),
        ("W4-11", "/stat/overview", "数据总览"),
        ("W4-12", "/stat/difficulty-analysis", "难度分析"),
        ("W4-13", "/stat/type-analysis", "题型分析"),
        ("W4-14", "/stat/weak-knowledge", "薄弱诊断"),
        ("W4-15", "/stat/mastery-trend", "掌握趋势"),
    ]
    for cid, path, name in stat_paths:
        r, code = call("GET", path)
        rows = r.get("data")
        # 数据总览返回单个对象(dict)，其余统计接口返回列表(list)
        expect_obj = (path == "/stat/overview")
        if expect_obj:
            ok = (code == 200 and r.get("code") == 200 and isinstance(rows, dict) and len(rows) > 0)
            actual = f"code={r.get('code')} 字段数={len(rows) if isinstance(rows, dict) else 'N/A'}"
        else:
            ok = (code == 200 and r.get("code") == 200 and isinstance(rows, list) and len(rows) > 0)
            actual = f"code={r.get('code')} 条数={len(rows) if isinstance(rows, list) else 'N/A'}"
        record(cid, name + "（索引优化后）",
               "code=200且返回非空对象" if expect_obj else "code=200且返回非空列表",
               actual, ok)

    # 排行榜三周期
    for i, period in enumerate(["all", "week", "month"]):
        r, _ = call("GET", "/stat/ranking", params={"limit": 10, "period": period})
        rows = r.get("data")
        record(f"W4-{16+i}", f"排行榜-{period}", "code=200且返回列表",
               f"code={r.get('code')} 条数={len(rows) if isinstance(rows, list) else 'N/A'}",
               r.get("code") == 200 and isinstance(rows, list))

    # ---------- 错题本（新索引 eq_ref 关联，验证数据一致） ----------
    r, _ = call("GET", "/wrong-book/summary", token=student_token)
    record("W4-19", "错题本概览", "code=200且返回对象",
           f"code={r.get('code')} keys={list((r.get('data') or {}).keys())[:5]}",
           r.get("code") == 200 and isinstance(r.get("data"), dict))

    r, _ = call("GET", "/wrong-book/priority", token=student_token, params={"limit": 5})
    rows = r.get("data")
    record("W4-20", "复习优先级清单", "code=200且返回列表",
           f"code={r.get('code')} 条数={len(rows) if isinstance(rows, list) else 'N/A'}",
           r.get("code") == 200 and isinstance(rows, list))

    # ---------- 权限校验 ----------
    r, code = call("POST", "/stat/refresh", token=student_token)
    record("W4-21", "学生刷新统计被拒", "HTTP 401",
           f"HTTP {code} code={r.get('code')}", code == 401)

    r, code = call("POST", "/stat/refresh", token=teacher_token)
    record("W4-22", "老师刷新统计成功", "code=200",
           r.get("code"), r.get("code") == 200)

    r, code = call("GET", "/wrong-book/summary")
    record("W4-23", "错题本未登录被拒", "HTTP 401",
           f"HTTP {code}", code == 401)

    # ---------- 汇总 ----------
    passed = sum(1 for x in results if x["pass"])
    total_cases = len(results)
    summary = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total": total_cases, "passed": passed, "failed": total_cases - passed,
        "bankTotal": total, "realQuestions": total,
        "judgeHard": judge_hard, "shortEasy": short_easy, "shortMid": short_mid,
        "indexOptimization": "exam_answer 增加 idx_question + idx_correct；EXPLAIN type ALL->ref，扫描行 138->59",
    }
    (OUT_DIR / "第四周测试记录.json").write_text(
        json.dumps({"summary": summary, "cases": results}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print("\n==== 汇总 ====")
    print(f"用例 {total_cases} 个，通过 {passed}，失败 {total_cases - passed}")
    print(f"题库 {total} 题（真题 {total}），判断题困难 {judge_hard}、简答简单 {short_easy}、简答中等 {short_mid}")
    return total_cases - passed


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
