# -*- coding: utf-8 -*-
"""全流程真实测试（2026-12-09）：老师登录 → 随机组卷 → 发布 → 学生开考 → 交卷判卷
→ 错题本（汇总/分布/分页/筛选）→ 统计（总览/知识点/掌握度/热门题/排行榜/刷新）→ 权限校验。
所有接口均调用本机真实后端 8080，结果落盘到 evidence/week3/ 供实训留痕。
"""
import json
import time
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime
from pathlib import Path

BASE = "http://127.0.0.1:8080/api"
ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "evidence" / "week3"
OUT_DIR.mkdir(parents=True, exist_ok=True)

steps = []
start_time = datetime.now()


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


def record(name, ok, detail):
    steps.append({
        "step": len(steps) + 1,
        "name": name,
        "ok": bool(ok),
        "time": datetime.now().strftime("%H:%M:%S"),
        "detail": detail,
    })
    flag = "PASS" if ok else "FAIL"
    print(f"[{flag}] {name}: {detail}")
    if not ok:
        raise AssertionError(name + ": " + str(detail))


def wrong_answer(q):
    ans = (q.get("answer") or "").strip()
    qtype = q.get("type")
    if qtype == 1:
        return "A" if ans.upper() != "A" else "B"
    if qtype == 2:
        return ans[:1] if len(ans) > 1 else "A"
    if qtype == 3:
        return "错" if ans == "对" else "对"
    return "回答不完整，缺少关键要点"


def main():
    # 1. 登录
    teacher, _ = call("POST", "/auth/login", {"username": "teacher", "password": "123456"})
    student, _ = call("POST", "/auth/login", {"username": "student", "password": "123456"})
    record("老师登录", teacher.get("code") == 200, teacher.get("data", {}).get("realName"))
    record("学生登录", student.get("code") == 200, student.get("data", {}).get("realName"))
    t_token, s_token = teacher["data"]["token"], student["data"]["token"]
    s_name = student["data"]["realName"]

    # 2. 随机组卷 + 发布
    paper_name = f"全流程综合测试卷-{datetime.now().strftime('%m%d%H%M')}"
    created, _ = call("POST", "/paper/random", {
        "name": paper_name, "totalScore": 100, "count": 10,
        "easyRatio": 4, "mediumRatio": 3, "hardRatio": 3
    }, token=t_token)
    record("老师随机组卷", created.get("code") == 200, f"paperId={created.get('data')}")
    paper_id = created["data"]

    published, _ = call("PUT", f"/paper/{paper_id}/publish", token=t_token)
    record("试卷发布", published.get("code") == 200, published.get("message"))

    detail, _ = call("GET", f"/paper/{paper_id}", token=t_token)
    questions = detail.get("data", {}).get("questions") or []
    record("试卷详情", len(questions) == 10, f"题目数={len(questions)}")

    # 3. 开考（recordId 现场获取，不猜）
    started, _ = call("POST", "/exam/start", {
        "paperId": paper_id, "studentName": s_name, "durationMinutes": 60
    }, token=s_token)
    record("学生开考", started.get("code") == 200, f"recordId={started.get('data')}")
    record_id = started["data"]

    # 4. 交卷：故意答错约 2/3，触发错题本；主观题给部分答案触发 AI 判卷
    answers = []
    for i, q in enumerate(questions):
        correct = (i % 3 == 0)
        answers.append({
            "questionId": q["questionId"],
            "studentAnswer": (q.get("answer") or "").strip() if correct else wrong_answer(q)
        })
    submitted, _ = call("POST", "/exam/submit", {"recordId": record_id, "answers": answers}, token=s_token)
    result = submitted.get("data") or {}
    record("交卷自动判卷", submitted.get("code") == 200 and len(result.get("details", [])) == 10,
           f"总分={result.get('totalScore')} 明细={len(result.get('details', []))}")
    engines = sorted({d.get("engine") for d in result.get("details", [])})
    record("判卷引擎", bool(engines), f"engine={engines}")

    # 5. 错题本：学生只看自己
    summary, _ = call("GET", "/wrong-book/summary", token=s_token)
    record("错题本概览", summary.get("code") == 200 and (summary["data"]["total"] or 0) > 0,
           summary.get("data"))

    dist, _ = call("GET", "/wrong-book/distribution", token=s_token)
    record("错题知识点分布", dist.get("code") == 200 and len(dist.get("data") or []) > 0,
           (dist.get("data") or [])[:5])

    wrong_page, _ = call("GET", "/wrong-book/questions", token=s_token,
                         params={"pageNum": 1, "pageSize": 5, "status": "unmastered"})
    rows = wrong_page.get("data", {}).get("records") or []
    record("错题分页列表", wrong_page.get("code") == 200 and len(rows) > 0,
           f"total={wrong_page.get('data',{}).get('total')} 本页={len(rows)}")

    if rows:
        knowledge = rows[0]["knowledge"]
        filtered, _ = call("GET", "/wrong-book/questions", token=s_token,
                           params={"pageNum": 1, "pageSize": 5, "knowledge": knowledge})
        record("错题按知识点筛选", filtered.get("code") == 200,
               f"knowledge={knowledge} total={filtered.get('data',{}).get('total')}")

    # 6. 知识点与统计模块
    kd, _ = call("GET", "/stat/knowledge-distribution", token=s_token)
    kd_data = kd.get("data") or []
    record("知识点分布（仅叶子）", kd.get("code") == 200 and len(kd_data) == 12 and
           all(x.get("name") and x.get("value", 0) >= 0 for x in kd_data),
           f"知识点数={len(kd_data)}")

    mastery, _ = call("GET", "/stat/knowledge-mastery", token=s_token)
    record("知识点掌握度", mastery.get("code") == 200 and bool(mastery.get("data")),
           (mastery.get("data") or [])[:3])

    hot, _ = call("GET", "/stat/hot-questions", params={"limit": 5}, token=s_token)
    hot_data = hot.get("data") or []
    record("热门题目推荐", hot.get("code") == 200 and len(hot_data) == 5 and
           all(x.get("reason") and x.get("knowledge") for x in hot_data),
           hot_data[:2])

    weak, _ = call("GET", "/stat/weak-knowledge", token=s_token)
    record("薄弱知识点诊断", weak.get("code") == 200, f"数量={len(weak.get('data') or [])}")

    rank_all, _ = call("GET", "/stat/ranking", params={"limit": 10, "period": "all"}, token=s_token)
    names = [x.get("name") for x in (rank_all.get("data") or [])]
    record("排行榜总榜", rank_all.get("code") == 200 and s_name in names,
           f"上榜考生={names}")

    for period in ["week", "month"]:
        rp, _ = call("GET", "/stat/ranking", params={"limit": 10, "period": period}, token=s_token)
        record(f"排行榜-{period}", rp.get("code") == 200, f"人数={len(rp.get('data') or [])}")

    # 7. 权限与缓存刷新
    denied, http_code = call("POST", "/stat/refresh", token=s_token)
    record("学生禁止刷新统计", http_code == 401 and denied.get("code") == 401, denied.get("message"))

    refreshed, _ = call("POST", "/stat/refresh", token=t_token)
    record("老师刷新统计缓存", refreshed.get("code") == 200, f"清除缓存={refreshed.get('data')}")

    overview, _ = call("GET", "/stat/overview", token=t_token)
    record("数据总览", overview.get("code") == 200, overview.get("data"))

    elapsed = (datetime.now() - start_time).total_seconds()
    payload = {
        "testDate": start_time.strftime("%Y-%m-%d"),
        "startTime": start_time.strftime("%H:%M:%S"),
        "elapsedSeconds": round(elapsed, 2),
        "paperId": paper_id,
        "recordId": record_id,
        "studentName": s_name,
        "examScore": result.get("totalScore"),
        "steps": steps,
        "keyData": {
            "wrongSummary": summary.get("data"),
            "wrongDistributionTop5": (dist.get("data") or [])[:5],
            "wrongFirstPage": rows[:3],
            "knowledgeDistributionCount": len(kd_data),
            "hotQuestionsTop2": hot_data[:2],
            "rankingNames": names,
            "overview": overview.get("data"),
        }
    }
    json_path = OUT_DIR / "全流程真实测试记录_20261209.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        f"# 全流程真实测试记录（{payload['testDate']}）",
        "",
        f"- 开始时间：{payload['startTime']}",
        f"- 执行耗时：{payload['elapsedSeconds']} 秒",
        f"- 测试试卷：{paper_name}（ID={paper_id}）",
        f"- 考试记录：ID={record_id}，考生={s_name}",
        f"- 本次得分：{result.get('totalScore')} 分，判卷引擎={engines}",
        f"- 通过步骤：{sum(1 for s in steps if s['ok'])}/{len(steps)}",
        "",
        "## 执行步骤",
        "",
    ]
    for s in steps:
        lines.append(f"{s['step']}. [{('通过' if s['ok'] else '失败')}] {s['name']}（{s['time']}）：{json.dumps(s['detail'], ensure_ascii=False)}")
    lines += [
        "",
        "## 关键数据",
        "",
        f"- 错题本概览：{json.dumps(summary.get('data'), ensure_ascii=False)}",
        f"- 错题知识点 Top5：{json.dumps((dist.get('data') or [])[:5], ensure_ascii=False)}",
        f"- 知识点分布：{len(kd_data)} 个叶子知识点，无根节点 0 值干扰",
        f"- 热门题目 Top2：{json.dumps(hot_data[:2], ensure_ascii=False)}",
        f"- 排行榜上榜考生：{names}",
        f"- 数据总览：{json.dumps(overview.get('data'), ensure_ascii=False)}",
        "",
        f"详细结构化记录见 `全流程真实测试记录_20261209.json`。",
    ]
    md_path = OUT_DIR / "全流程真实测试记录_20261209.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print("\nEVIDENCE:", json_path)
    print("EVIDENCE:", md_path)


if __name__ == "__main__":
    main()
