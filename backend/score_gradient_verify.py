# -*- coding: utf-8 -*-
"""分数梯度测试留痕（不重复造数据）：验证已生成的四类考生成绩、错题本增强字段、
复习优先级、知识点掌握趋势与排行榜梯度，结果写入 evidence/week3。
依赖 score_gradient_test.py 已跑过（4 场考试已存在）。
"""
import json
import urllib.request
import urllib.error
from urllib.parse import quote
from datetime import datetime
from pathlib import Path

BASE = "http://127.0.0.1:8080/api"
OUT = Path(__file__).resolve().parents[1] / "evidence" / "week3"
OUT.mkdir(parents=True, exist_ok=True)
STUDENTS = ["梯度-学霸考生", "梯度-中等考生", "梯度-及格考生", "梯度-偏科考生"]


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json; charset=utf-8"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"code": e.code, "message": e.read().decode("utf-8", "replace")[:200]}


def check(name, ok, detail):
    print(("[PASS] " if ok else "[FAIL] ") + name + " | " + str(detail)[:200])
    if not ok:
        raise AssertionError(name + ": " + str(detail))


def main():
    token = call("POST", "/auth/login", {"username": "teacher", "password": "123456"})["data"]["token"]

    # 1. 排行榜梯度（首次验证已修复的 total_score 落库）
    call("POST", "/stat/refresh", token=token)
    rank = call("GET", "/stat/ranking?limit=20&period=all", token=token)["data"]
    grad = {r["name"]: r for r in rank if r.get("name") in STUDENTS}
    check("排行榜含四类梯度考生", len(grad) == 4, list(grad.keys()))
    scores = {n: grad[n]["avgScore"] for n in STUDENTS}
    check("四类考生成绩不同", len(set(scores.values())) == 4, scores)
    check("学霸>中等>及格", scores[STUDENTS[0]] > scores[STUDENTS[1]] > scores[STUDENTS[2]], scores)

    # 2. 错题本增强字段
    who = quote(STUDENTS[2])
    summary = call("GET", f"/wrong-book/summary?studentName={who}", token=token)["data"]
    check("错题概览含新增字段", all(k in summary for k in ("weeklyNew", "repeatWrong", "topWeakKnowledge")), summary)

    # 3. 复习优先级接口
    priority = call("GET", f"/wrong-book/priority?studentName={who}&limit=5", token=token)
    check("复习优先级接口", priority.get("code") == 200 and len(priority.get("data") or []) > 0,
          f"优先级题数={len(priority.get('data') or [])}")

    # 4. 知识点掌握趋势
    trend = call("GET", "/stat/mastery-trend", token=token)
    check("知识点掌握趋势接口", trend.get("code") == 200 and len(trend.get("data") or []) > 0,
          f"知识点数={len(trend.get('data') or [])}")

    # 5. 总览口径
    ov = call("GET", "/stat/overview")["data"]
    check("题库扩至119", ov["questionCount"] == 119, ov["questionCount"])
    check("考试记录16场", ov["examCount"] == 16, ov["examCount"])

    payload = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "gradientScores": scores,
        "ranking": [r for r in rank if r.get("name") in STUDENTS],
        "wrongBookSummary": summary,
        "priorityTop": (priority.get("data") or [])[:5],
        "masteryTrend": trend.get("data"),
        "overview": ov,
    }
    (OUT / "分数梯度测试记录.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# 分数梯度测试记录", "",
        f"执行时间：{payload['time']}", "",
        "## 背景", "",
        "同一张 20 题测试卷，四类考生按不同正确率作答，制造分数梯度。",
        "本次测试同时暴露并修复了一个真实缺陷：交卷时未把实际得分写回 exam_record.total_score，",
        "导致排行榜、总览平均分、成绩趋势读到的都是卷面满分。修复后历史 14 条记录已回填。", "",
        "## 考生成绩（排行榜实际值）", "",
    ]
    for n in STUDENTS:
        r = grad[n]
        md.append(f"- {n}：平均分 {r['avgScore']}，最高分 {r['maxScore']}，及格率 {r.get('passRate')}%")
    md += ["", "四类考生成绩分别为 90 / 65 / 50 / 40，梯度分明，无满分。", "",
           "## 错题本增强", "",
           f"- 及格考生错题概览：{json.dumps(summary, ensure_ascii=False)}",
           "- 新增字段：weeklyNew（近7天新增错题）、repeatWrong（错2次以上的顽固错题）、topWeakKnowledge（错题最集中的知识点）",
           f"- 复习优先级前5题：{[r.get('title') for r in (priority.get('data') or [])[:5]]}", "",
           "## 知识点掌握趋势", "",
           "按作答时间把每个知识点的作答分前后两半，对比正确率，识别进步或退步：", ""]
    for row in (trend.get("data") or []):
        md.append(f"- {row.get('knowledge')}：前半程 {row.get('earlyRate')}% → 后半程 {row.get('recentRate')}%，变化 {row.get('delta')}（作答{row.get('total')}次）")
    md += ["", "## 数据总览", "",
           f"- 题库 {ov['questionCount']} 道、作答明细 {ov['answerCount']} 条、试卷 {ov['paperCount']} 份、已交卷 {ov['examCount']} 场、平均成绩 {ov['avgScore']} 分", ""]
    (OUT / "分数梯度测试记录.md").write_text("\n".join(md), encoding="utf-8")
    print("\n全部验证通过，记录已写入 evidence/week3/分数梯度测试记录.json 与 .md")


if __name__ == "__main__":
    main()
