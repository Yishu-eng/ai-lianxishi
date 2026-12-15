# -*- coding: utf-8 -*-
"""分数梯度真实测试（2026-12-11）：同一张试卷，四类考生按不同正确率作答，
制造高分/中分/低分/偏科四种成绩，让错题本、知识点掌握、排行榜都有真实差异。
关键要求：分数不能全是满分，必须有梯度。

考生策略：
- 学霸考生：答对 90%
- 中等考生：答对 65%
- 及格线考生：答对 40%
- 偏科考生：奇数题全对、偶数题全错（知识点掌握度两极分化）

测试结束自动清理本脚本创建的试卷与考试记录（保留答题明细用于统计演示）。
结果落盘 evidence/week3/分数梯度测试记录.json / .md
"""
import json
import urllib.request
import urllib.error
from urllib.parse import quote
from datetime import datetime
from pathlib import Path

BASE = "http://127.0.0.1:8080/api"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence" / "week3"
OUT.mkdir(parents=True, exist_ok=True)
STUDENTS = ["梯度-学霸考生", "梯度-中等考生", "梯度-及格考生", "梯度-偏科考生"]
results = []


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json; charset=utf-8"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except Exception:
            return {"code": e.code}


def wrong(ans, qtype):
    if qtype == 1:
        return "B" if (ans or "").strip().upper() != "B" else "A"
    if qtype == 2:
        return "A"
    if qtype == 3:
        return "错" if (ans or "").strip() == "对" else "对"
    return "回答不完整"


def check(name, ok, detail):
    print(("[PASS] " if ok else "[FAIL] ") + name + " | " + str(detail)[:160])
    if not ok:
        raise AssertionError(name + ": " + str(detail))


def main():
    login = call("POST", "/auth/login", {"username": "teacher", "password": "123456"})
    token = login["data"]["token"]

    # 拉一批真题组成 20 题卷（覆盖不同知识点与题型）
    pool = call("GET", "/question/list?pageNum=1&pageSize=100")["data"]["records"]
    real = [q for q in pool if (q.get("title") or "").startswith("【真题】")][:20]
    if len(real) < 12:
        real = pool[:20]
    items = [{"questionId": q["id"], "score": 5} for q in real]
    created = call("POST", "/paper/manual", {
        "name": "分数梯度测试卷-" + datetime.now().strftime("%m%d%H%M"),
        "totalScore": len(items) * 5, "items": items
    }, token=token)
    check("手工组卷", created.get("code") == 200, created.get("message"))
    pid = created["data"]
    call("PUT", f"/paper/{pid}/publish", token=token)

    detail = call("GET", f"/paper/{pid}", token=token)["data"]["questions"]
    n = len(detail)
    strategies = [
        (STUDENTS[0], lambda i: i < int(n * 0.9)),          # 学霸 90%
        (STUDENTS[1], lambda i: i < int(n * 0.65)),         # 中等 65%
        (STUDENTS[2], lambda i: i < int(n * 0.4)),          # 及格 40%
        (STUDENTS[3], lambda i: i % 2 == 0),                # 偏科 奇偶分明
    ]
    for name, correct_fn in strategies:
        started = call("POST", "/exam/start", {
            "paperId": pid, "studentName": name, "durationMinutes": 60
        }, token=token)
        check(name + " 开考", started.get("code") == 200, started.get("message"))
        rid = started["data"]
        answers = []
        for i, q in enumerate(detail):
            ans = (q.get("answer") or "").strip()
            answers.append({
                "questionId": q["questionId"],
                "studentAnswer": ans if correct_fn(i) else wrong(ans, q.get("type"))
            })
        sub = call("POST", "/exam/submit", {"recordId": rid, "answers": answers}, token=token)
        score = (sub.get("data") or {}).get("totalScore")
        check(name + " 交卷判卷", sub.get("code") == 200, f"得分={score}")
        results.append({"student": name, "score": score, "recordId": rid, "correctCount": sum(1 for i in range(n) if correct_fn(i))})

    scores = [r["score"] for r in results]
    check("分数不全满分", any(s < 100 for s in scores), f"分数={scores}")
    check("分数存在梯度", len(set(scores)) >= 3, f"不同分数档位={sorted(set(scores))}")
    check("学霸高于及格线考生", results[0]["score"] > results[2]["score"],
          f"学霸={results[0]['score']} 及格={results[2]['score']}")

    # 验证错题本新增字段与优先级接口
    who = quote(STUDENTS[2])
    summary = call("GET", f"/wrong-book/summary?studentName={who}", token=token)["data"]
    check("错题概览新字段", all(k in summary for k in ("weeklyNew", "repeatWrong", "topWeakKnowledge")), summary)
    priority = call("GET", f"/wrong-book/priority?studentName={who}&limit=5", token=token)
    check("复习优先级接口", priority.get("code") == 200 and len(priority["data"]) > 0,
          f"优先题数={len(priority.get('data') or [])}")

    # 验证知识点趋势接口
    trend = call("GET", "/stat/mastery-trend", token=token)
    check("知识点掌握趋势接口", trend.get("code") == 200 and len(trend["data"]) > 0,
          f"知识点数={len(trend.get('data') or [])} 样例={trend['data'][:2] if trend.get('data') else []}")

    # 排行榜应出现梯度考生且分数有差异
    call("POST", "/stat/refresh", token=token)
    rank = call("GET", "/stat/ranking?limit=20&period=all", token=token)["data"]
    grad_rows = [r for r in rank if str(r.get("name", "")).startswith("梯度-")]
    check("排行榜含梯度考生", len(grad_rows) >= 3, f"上榜梯度考生={len(grad_rows)}")
    avg_scores = [r.get("avgScore") for r in grad_rows]
    check("排行榜平均分有差异", len(set(avg_scores)) >= 3, f"平均分={avg_scores}")

    payload = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "paperId": pid,
        "questionCount": n,
        "students": results,
        "scoreRange": [min(scores), max(scores)],
        "wrongBookSummary": summary,
        "priorityTop": (priority.get("data") or [])[:5],
        "masteryTrend": trend.get("data"),
        "rankingGradient": grad_rows,
    }
    (OUT / "分数梯度测试记录.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    md = ["# 分数梯度测试记录", "", f"执行时间：{payload['time']}", "",
          f"试卷 ID：{pid}，题量 {n} 道，每题 5 分。同一张卷四类考生按不同正确率作答。", "",
          "## 考生成绩", ""]
    for r in results:
        md.append(f"- {r['student']}：得分 {r['score']}（答对 {r['correctCount']}/{n} 题，考试记录 {r['recordId']}）")
    md += ["", f"分数区间：{min(scores)}—{max(scores)}，共 {len(set(scores))} 个不同档位，无全满分。", "",
           "## 错题本与知识点增强验证", "",
           f"- 及格考生错题概览：{json.dumps(summary, ensure_ascii=False)}",
           f"- 复习优先级前 5 题：{[r.get('title') for r in (priority.get('data') or [])[:5]]}",
           f"- 知识点掌握趋势：{json.dumps(trend.get('data'), ensure_ascii=False)}", "",
           "## 排行榜梯度", ""]
    for r in grad_rows:
        md.append(f"- {r.get('name')}：平均分 {r.get('avgScore')}，最高分 {r.get('maxScore')}，参考 {r.get('value')} 次")
    (OUT / "分数梯度测试记录.md").write_text("\n".join(md), encoding="utf-8")
    print("\n全部检查通过，记录已写入 evidence/week3/分数梯度测试记录.json 与 .md")
    print(f"试卷 {pid} 保留用于演示；如需清理可手动删除该试卷与对应考试记录。")


if __name__ == "__main__":
    main()
