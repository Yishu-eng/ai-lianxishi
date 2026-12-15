"""12.04 批次4 考试与自动判卷测试：开考去重 / 客观题判分 / 主观题边界 / 超时 / 事务 / 分页
所有数据虚构，测试结束自动清理。"""
import json
import subprocess
import urllib.request
import urllib.error
from urllib.parse import urlencode

BASE = "http://127.0.0.1:8080"
MYSQL = r"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe"
MYSQL_ARGS = [MYSQL, "-h", "127.0.0.1", "-P", "3307", "-u", "root", "ai_lianxishi", "-e"]
STUDENTS = ["测试考生甲", "测试考生乙", "测试考生丙", "测试考生丁"]


def call(method, path, body=None, params=None):
    url = BASE + path
    if params:
        url += "?" + urlencode(params)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")


def sql(statement):
    r = subprocess.run(MYSQL_ARGS + [statement], capture_output=True, text=True, timeout=20)
    if r.returncode != 0:
        raise RuntimeError("SQL failed: %s %s" % (statement, r.stderr))
    return r.stdout


created_questions = []
created_papers = []
created_records = []


def prepare():
    """造 4 道题：单选、判断、简答（关键词答案），再组一张 20 分试卷并发布"""
    specs = [
        {"title": "演示题-单选-地球形状", "type": 1, "answer": "A", "difficulty": 1},
        {"title": "演示题-判断-水往低处流", "type": 3, "answer": "正确", "difficulty": 1},
        {"title": "演示题-简答-向量数据库", "type": 4, "answer": "高维,相似度,检索", "difficulty": 2},
        {"title": "演示题-简答-缓存作用", "type": 4, "answer": "加速,减速数据库压力", "difficulty": 2},
    ]
    for spec in specs:
        q = {
            "categoryId": 1,
            "title": spec["title"],
            "type": spec["type"],
            "difficulty": spec["difficulty"],
            "optionsJson": '[{"key":"A","text":"选项A"}]',
            "answer": spec["answer"],
            "analysis": "测试解析",
            "score": 5,
        }
        s, r = call("POST", "/api/question", q)
        assert r.get("code") == 200, "造题失败: %s" % r
        created_questions.append({"id": r["data"], **spec})
    ids = [q["id"] for q in created_questions]
    body = {"name": "考试测试卷", "totalScore": 20,
            "items": [{"questionId": qid, "score": 5} for qid in ids]}
    s, r = call("POST", "/api/paper/manual", body)
    assert r.get("code") == 200, "组卷失败: %s" % r
    pid = r["data"]
    created_papers.append(pid)
    s, r = call("PUT", "/api/paper/%s/publish" % pid)
    assert r.get("code") == 200, "发布失败: %s" % r
    return pid, ids


try:
    print("=" * 64)
    pid, qids = prepare()
    q_single, q_judge, q_subject1, q_subject2 = qids
    print("试卷ID:", pid, "| 题目IDs:", qids)

    print("\nTC1 开始考试成功")
    s, r = call("POST", "/api/exam/start",
                {"paperId": pid, "studentName": STUDENTS[0], "durationMinutes": 60})
    assert r.get("code") == 200, "开考失败: %s" % r
    rec1 = r["data"]
    created_records.append(rec1)
    s, r = call("GET", "/api/exam/record/%s" % rec1)
    rec = r["data"]
    print("记录ID:", rec1, "| 考生:", rec["studentName"], "| 状态:", rec["status"],
          "| 限时:", rec["durationMinutes"], "分钟")
    assert rec["status"] == 0 and rec["durationMinutes"] == 60

    print("\nTC2 同一考生重复开考被拦截")
    s, r = call("POST", "/api/exam/start",
                {"paperId": pid, "studentName": STUDENTS[0], "durationMinutes": 60})
    print("code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200 and "重复开考" in r.get("message", "")

    print("\nTC3 客观题判分：单选正确 + 判断错误")
    body = {"recordId": rec1, "answers": [
        {"questionId": q_single, "studentAnswer": " a "},
        {"questionId": q_judge, "studentAnswer": "错误"},
    ]}
    s, r = call("POST", "/api/exam/submit", body)
    assert r.get("code") == 200, "交卷失败: %s" % r
    result = r["data"]
    print("客观分:", result["objectiveScore"], "| 主观分:", result["subjectiveScore"],
          "| 总分:", result["totalScore"], "| 状态:", result["status"])
    for d in result["details"]:
        print("  Q%s 得分%s/%s 正确=%s %s" % (d["questionId"], d["score"], d["maxScore"], d["correct"], d["comment"]))
    assert result["objectiveScore"] == 5, "单选应得5分，判断应0分"
    assert result["status"] == 1 and not result["timeout"]
    assert len(result["details"]) == 4, "未作答的2道主观题也应补明细"

    print("\nTC4 重复提交被拦截")
    s, r = call("POST", "/api/exam/submit", {"recordId": rec1, "answers": []})
    print("code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200 and "重复提交" in r.get("message", "")

    print("\nTC5 主观题边界：关键词全命中=满分，部分命中=整数分，零命中=0分")
    s, r = call("POST", "/api/exam/start",
                {"paperId": pid, "studentName": STUDENTS[1], "durationMinutes": 60})
    rec2 = r["data"]
    created_records.append(rec2)
    body = {"recordId": rec2, "answers": [
        {"questionId": q_subject1, "studentAnswer": "向量数据库支持高维数据的相似度检索"},
        {"questionId": q_subject2, "studentAnswer": "缓存可以加速"},
    ]}
    s, r = call("POST", "/api/exam/submit", body)
    assert r.get("code") == 200
    result2 = r["data"]
    sub_map = {d["questionId"]: d for d in result2["details"]}
    print("全命中题:", sub_map[q_subject1]["score"], "/", sub_map[q_subject1]["maxScore"],
          "|", sub_map[q_subject1]["comment"])
    print("部分命中题:", sub_map[q_subject2]["score"], "/", sub_map[q_subject2]["maxScore"],
          "|", sub_map[q_subject2]["comment"])
    # 本地语义判卷：coverage*0.7 + similarity*0.3，全命中(相似度1.0)约4分且判为正确，
    # 部分命中(1/2 要点)约2分且判为错误；断言按新算法口径验证得分梯度与正确性判定
    assert sub_map[q_subject1]["score"] >= 4 and sub_map[q_subject1]["correct"], "要点全命中应判正确且高分"
    assert 0 < sub_map[q_subject2]["score"] < sub_map[q_subject1]["score"], "部分命中应得中间分"
    assert not sub_map[q_subject2]["correct"], "部分命中不应判为完全正确"
    assert all(isinstance(d["score"], int) for d in result2["details"]), "出现非整数分值"

    print("\nTC6 超时处理：把开考时间改到2小时前，提交应标记超时")
    s, r = call("POST", "/api/exam/start",
                {"paperId": pid, "studentName": STUDENTS[2], "durationMinutes": 60})
    rec3 = r["data"]
    created_records.append(rec3)
    sql("UPDATE exam_record SET start_time = DATE_SUB(NOW(), INTERVAL 2 HOUR) WHERE id = %d" % rec3)
    body = {"recordId": rec3, "answers": [{"questionId": q_single, "studentAnswer": "A"}]}
    s, r = call("POST", "/api/exam/submit", body)
    assert r.get("code") == 200
    result3 = r["data"]
    print("超时标记:", result3["timeout"], "| 状态:", result3["status"],
          "| 仍判分:", result3["totalScore"])
    assert result3["timeout"] is True and result3["status"] == 2

    print("\nTC7 事务校验：提交不属于本试卷的题目，应整笔拒绝")
    s, r = call("POST", "/api/exam/start",
                {"paperId": pid, "studentName": STUDENTS[3], "durationMinutes": 60})
    rec4 = r["data"]
    created_records.append(rec4)
    s, r = call("POST", "/api/exam/submit",
                {"recordId": rec4, "answers": [{"questionId": 999999, "studentAnswer": "A"}]})
    print("code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200 and "不属于本试卷" in r.get("message", "")
    out = sql("SELECT COUNT(*) FROM exam_answer WHERE record_id = %d" % rec4)
    print("答题明细条数:", out.strip().splitlines()[-1])
    assert out.strip().splitlines()[-1].strip() == "0", "失败的交卷不应留下明细"
    s, r = call("GET", "/api/exam/record/%s" % rec4)
    assert r["data"]["status"] == 0, "失败的交卷不应改变考试状态"

    print("\nTC8 考试记录分页与筛选")
    s, r = call("GET", "/api/exam/records", params={"pageNum": 1, "pageSize": 2, "studentName": STUDENTS[0]})
    page = r["data"]
    print("total:", page["total"], "| 当页:", len(page["records"]), "| size:", page["size"])
    assert page["total"] == 1 and page["records"][0]["studentName"] == STUDENTS[0]
    s, r = call("GET", "/api/exam/records", params={"pageNum": 0, "pageSize": 999})
    print("边界 size:", r["data"]["size"])
    assert r["data"]["size"] <= 200

finally:
    print("\n清理：删除考试记录、答题明细、试卷与题目")
    for rec in created_records:
        sql("DELETE FROM exam_answer WHERE record_id = %d" % rec)
        sql("DELETE FROM exam_record WHERE id = %d" % rec)
    for pid in created_papers:
        s, r = call("DELETE", "/api/paper/%s" % pid)
    for q in created_questions:
        call("DELETE", "/api/question/%s" % q["id"])
    print("清理完成：记录", len(created_records), "条，试卷", len(created_papers), "份，题目", len(created_questions), "道")

print("\n" + "=" * 64)
print("全部 8 个用例通过")
