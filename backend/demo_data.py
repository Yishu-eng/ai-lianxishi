"""演示数据准备：造 15 道虚构题目（每个难度 5 道），不清理，供周五现场演示用。
重复运行会先清掉旧演示题再重建，不会越堆越多。"""
import json
import urllib.request
import urllib.error
from urllib.parse import urlencode

BASE = "http://127.0.0.1:8080"


def call(method, path, body=None, params=None):
    url = BASE + path
    if params:
        url += "?" + urlencode(params)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")


# 清掉旧的演示题（标题带"演示题"标记的）
s, r = call("GET", "/api/question/list", params={"keyword": "演示题", "pageSize": 200})
for q in r["data"]["records"]:
    call("DELETE", "/api/question/%s" % q["id"])
print("已清理旧演示题:", r["data"]["total"], "道")

created = []
for difficulty, label in ((1, "简单"), (2, "中等"), (3, "困难")):
    for i in range(1, 6):
        q = {
            "categoryId": 1,
            "title": "演示题-%s-%02d" % (label, i),
            "type": 1,
            "difficulty": difficulty,
            "optionsJson": '[{"key":"A","text":"选项A"},{"key":"B","text":"选项B"}]',
            "answer": "A",
            "analysis": "演示用解析",
            "score": 5,
        }
        s, r = call("POST", "/api/question", q)
        assert r.get("code") == 200, "造题失败: %s" % r
        created.append(r["data"])
print("已创建演示题:", len(created), "道")
print("题目ID列表:", created)

# 用前 4 道造一个 20 分的手工卷，方便演示详情
body = {
    "name": "演示试卷-手工组卷",
    "totalScore": 20,
    "items": [{"questionId": qid, "score": 5} for qid in created[:4]],
}
s, r = call("POST", "/api/paper/manual", body)
assert r.get("code") == 200, "造卷失败: %s" % r
pid = r["data"]
print("已创建演示试卷 ID:", pid)

s, r = call("GET", "/api/paper/%s" % pid)
d = r["data"]
print("试卷详情: 题数=%d, 总分=%d, 明细=%s" % (
    d["questionCount"], sum(q["score"] for q in d["questions"]),
    [(q["sortOrder"], q["title"], q["score"]) for q in d["questions"]]))

# 再造一个随机卷，演示比例抽题
body = {"name": "演示试卷-随机抽题", "totalScore": 100, "count": 10,
        "easyRatio": 5, "mediumRatio": 3, "hardRatio": 2}
s, r = call("POST", "/api/paper/random", body)
assert r.get("code") == 200, "随机造卷失败: %s" % r
pid2 = r["data"]
s, r = call("GET", "/api/paper/%s" % pid2)
d2 = r["data"]
dist = {lv: sum(1 for q in d2["questions"] if q["difficulty"] == lv) for lv in (1, 2, 3)}
print("随机卷 ID:", pid2, "| 题数", len(d2["questions"]), "| 难度分布", dist,
      "| 分值合计", sum(q["score"] for q in d2["questions"]))

# 发布手工卷，供考试演示用（开考要求试卷已发布）
call("PUT", "/api/paper/%s/publish" % pid)

# 造一场已交卷的演示考试，老师能直接看到判卷结果和考试记录
s, r = call("POST", "/api/exam/start",
            {"paperId": pid, "studentName": "演示考生", "durationMinutes": 60})
if r.get("code") == 200:
    record_id = r["data"]
    answers = [{"questionId": q["questionId"], "studentAnswer": "A"}
               for q in d["questions"][:2]]
    s, r = call("POST", "/api/exam/submit", {"recordId": record_id, "answers": answers})
    if r.get("code") == 200:
        res = r["data"]
        print("演示考试: 记录ID=%d | 客观分=%d | 主观分=%d | 总分=%d" % (
            record_id, res["objectiveScore"], res["subjectiveScore"], res["totalScore"]))
print("\n演示数据已就绪，明天打开 Knife4j 直接能看。")
