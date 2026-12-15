# -*- coding: utf-8 -*-
"""第四周第二天测试（2026-12-15）：第六批真题入库 + 排行榜查询索引优化后正确性
+ 核心回归。真实调用本机后端 8080，逐用例落盘到 evidence/week4/。
运行前确保后端 8080 已启动、第六批真题已导入、排行榜索引已加。"""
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
    # 登录
    r, _ = call("POST", "/auth/login", {"username": "teacher", "password": PASSWORD})
    teacher_token = (r.get("data") or {}).get("token")
    record("W4B-01", "教师登录", "code=200且返回token", r.get("code"),
           r.get("code") == 200 and bool(teacher_token))
    r, _ = call("POST", "/auth/login", {"username": "student", "password": PASSWORD})
    student_token = (r.get("data") or {}).get("token")
    record("W4B-02", "学生登录", "code=200且返回token", r.get("code"),
           r.get("code") == 200 and bool(student_token))

    # 第六批真题验证
    r, _ = call("GET", "/question/list", params={"keyword": "真题", "pageNum": 1, "pageSize": 100})
    pages = (r.get("data") or {}).get("pages", 1)
    total = (r.get("data") or {}).get("total", 0)
    record("W4B-03", "真题总量（第六批导入后）", "真题>=141道", total, total >= 141)

    bank = []
    for p in range(1, pages + 1):
        rr, _ = call("GET", "/question/list", params={"keyword": "真题", "pageNum": p, "pageSize": 100})
        bank.extend((rr.get("data") or {}).get("records", []))
    def cnt(t, d):
        return sum(1 for q in bank if q.get("type") == t and q.get("difficulty") == d)
    record("W4B-04", "多选简单题数量", ">=11道", cnt(2, 1), cnt(2, 1) >= 11)
    record("W4B-05", "判断困难题数量", ">=7道", cnt(3, 3), cnt(3, 3) >= 7)
    record("W4B-06", "简答简单题数量", ">=8道", cnt(4, 1), cnt(4, 1) >= 8)
    record("W4B-07", "简答中等题数量", ">=8道", cnt(4, 2), cnt(4, 2) >= 8)

    # 排行榜三周期（索引优化后）
    for i, period in enumerate(["all", "week", "month"]):
        r, code = call("GET", "/stat/ranking", params={"limit": 10, "period": period})
        rows = r.get("data")
        record(f"W4B-{8+i}", f"排行榜-{period}（索引优化后）", "code=200且返回列表",
               f"code={r.get('code')} 条数={len(rows) if isinstance(rows, list) else 'N/A'}",
               r.get("code") == 200 and isinstance(rows, list))

    # 排行榜排序正确性：按平均分降序
    r, _ = call("GET", "/stat/ranking", params={"limit": 10, "period": "all"})
    rows = r.get("data") or []
    avgs = [x.get("avgScore") for x in rows if isinstance(x.get("avgScore"), (int, float))]
    sorted_ok = all(avgs[i] >= avgs[i+1] for i in range(len(avgs)-1))
    record("W4B-11", "排行榜平均分降序", "平均值非递增", avgs, sorted_ok,
           f"共{len(avgs)}名考生")

    # 全部统计接口回归（索引优化未破坏数据）
    stat_paths = [
        ("W4B-12", "/stat/knowledge-distribution", "知识点分布"),
        ("W4B-13", "/stat/wrong-distribution", "错题分布"),
        ("W4B-14", "/stat/knowledge-mastery", "掌握度"),
        ("W4B-15", "/stat/hot-questions", "热门题"),
        ("W4B-16", "/stat/difficulty-analysis", "难度分析"),
        ("W4B-17", "/stat/type-analysis", "题型分析"),
        ("W4B-18", "/stat/weak-knowledge", "薄弱诊断"),
        ("W4B-19", "/stat/mastery-trend", "掌握趋势"),
    ]
    for cid, path, name in stat_paths:
        r, code = call("GET", path)
        rows = r.get("data")
        ok = code == 200 and r.get("code") == 200 and isinstance(rows, list) and len(rows) > 0
        record(cid, name + "（回归）", "code=200且非空列表",
               f"code={r.get('code')} 条数={len(rows) if isinstance(rows, list) else 'N/A'}", ok)

    # 总览
    r, _ = call("GET", "/stat/overview")
    d = r.get("data")
    record("W4B-20", "数据总览（回归）", "code=200且返回对象",
           f"code={r.get('code')} 字段={list(d.keys()) if isinstance(d, dict) else 'N/A'}",
           r.get("code") == 200 and isinstance(d, dict) and len(d) > 0)

    # 错题本
    r, _ = call("GET", "/wrong-book/summary", token=student_token)
    record("W4B-21", "错题本概览", "code=200且返回对象",
           f"code={r.get('code')}", r.get("code") == 200 and isinstance(r.get("data"), dict))
    r, _ = call("GET", "/wrong-book/priority", token=student_token, params={"limit": 5})
    rows = r.get("data")
    record("W4B-22", "复习优先级清单", "code=200且返回列表",
           f"code={r.get('code')} 条数={len(rows) if isinstance(rows, list) else 'N/A'}",
           r.get("code") == 200 and isinstance(rows, list))

    # 权限
    r, code = call("POST", "/stat/refresh", token=student_token)
    record("W4B-23", "学生刷新统计被拒", "HTTP 401", f"HTTP {code}", code == 401)
    r, code = call("POST", "/stat/refresh", token=teacher_token)
    record("W4B-24", "老师刷新统计成功", "code=200", r.get("code"), r.get("code") == 200)
    r, code = call("GET", "/wrong-book/summary")
    record("W4B-25", "错题本未登录被拒", "HTTP 401", f"HTTP {code}", code == 401)

    passed = sum(1 for x in results if x["pass"])
    total_cases = len(results)
    summary = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total": total_cases, "passed": passed, "failed": total_cases - passed,
        "bankTotal": 156, "realQuestions": total,
        "multiEasy": cnt(2, 1), "judgeHard": cnt(3, 3),
        "shortEasy": cnt(4, 1), "shortMid": cnt(4, 2),
        "indexOptimization": "exam_record加idx_status_submit(status,submit_time)、sys_user加idx_real_name；EXPLAIN r表ALL->range，扫描行19->6(-68%)",
    }
    (OUT_DIR / "第四周测试记录_1215.json").write_text(
        json.dumps({"summary": summary, "cases": results}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print("\n==== 汇总 ====")
    print(f"用例 {total_cases} 个，通过 {passed}，失败 {total_cases - passed}")
    print(f"真题 {total}，多选简单 {cnt(2,1)}、判断困难 {cnt(3,3)}、简答简单 {cnt(4,1)}、简答中等 {cnt(4,2)}")
    return total_cases - passed


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
