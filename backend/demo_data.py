"""演示数据准备（幂等版）：题目按标题复用，ID 稳定不变。

重复运行不会删题重插，自增 ID 不再往上涨——录制脚本里写死的参数始终有效。
只在缺失时补造题目/试卷/考试，最后打印一份「演示参数速查表」，照着填即可。
"""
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


# ---------- 1. 题目：按标题复用，缺的才补 ----------
s, r = call("GET", "/api/question/list", params={"keyword": "演示题", "pageSize": 200})
existing = {q["title"]: q["id"] for q in r["data"]["records"]}

qids = []
created_count = 0
for difficulty, label in ((1, "简单"), (2, "中等"), (3, "困难")):
    for i in range(1, 6):
        title = "演示题-%s-%02d" % (label, i)
        if title in existing:
            qids.append(existing[title])
        else:
            q = {
                "categoryId": 1,
                "title": title,
                "type": 1,
                "difficulty": difficulty,
                "optionsJson": '[{"key":"A","text":"选项A"},{"key":"B","text":"选项B"}]',
                "answer": "A",
                "analysis": "演示用解析",
                "score": 5,
            }
            s, r = call("POST", "/api/question", q)
            assert r.get("code") == 200, "造题失败: %s" % r
            qids.append(r["data"])
            created_count += 1
print("演示题: 复用 %d 道, 新建 %d 道" % (len(qids) - created_count, created_count))
print("题目ID: 简单=%s | 中等=%s | 困难=%s" % (qids[:5], qids[5:10], qids[10:]))


# ---------- 2. 手工卷：复用已发布的那一份 ----------
def find_paper(keyword, published_only=False):
    s, r = call("GET", "/api/paper/list", params={"pageNum": 1, "pageSize": 200})
    rows = r["data"]["records"]
    rows = [p for p in rows if p["name"] == keyword]
    if published_only:
        rows = [p for p in rows if p["status"] == 1]
    return max(rows, key=lambda p: p["id"])["id"] if rows else None


manual_id = find_paper("演示试卷-手工组卷", published_only=True)
if manual_id is None:
    body = {
        "name": "演示试卷-手工组卷",
        "totalScore": 20,
        "items": [{"questionId": qid, "score": 5} for qid in qids[:4]],
    }
    s, r = call("POST", "/api/paper/manual", body)
    assert r.get("code") == 200, "造卷失败: %s" % r
    manual_id = r["data"]
    call("PUT", "/api/paper/%s/publish" % manual_id)
print("已发布手工卷 ID:", manual_id)

random_id = find_paper("演示试卷-随机抽题")
if random_id is None:
    body = {"name": "演示试卷-随机抽题", "totalScore": 100, "count": 10,
            "easyRatio": 5, "mediumRatio": 3, "hardRatio": 2}
    s, r = call("POST", "/api/paper/random", body)
    assert r.get("code") == 200, "随机造卷失败: %s" % r
    random_id = r["data"]
print("随机卷 ID:", random_id)

s, r = call("GET", "/api/paper/%s" % manual_id)
d = r["data"]


# ---------- 3. 考试：补一场已交卷的，保证记录页有数据 ----------
s, r = call("POST", "/api/exam/start",
            {"paperId": manual_id, "studentName": "演示考生", "durationMinutes": 60})
if r.get("code") == 200:
    record_id = r["data"]
    answers = [{"questionId": q["questionId"], "studentAnswer": "A"}
               for q in d["questions"][:2]]
    s, r = call("POST", "/api/exam/submit", {"recordId": record_id, "answers": answers})
    if r.get("code") == 200:
        res = r["data"]
        print("演示考试: 记录ID=%d | 客观分=%d | 主观分=%d | 总分=%d" % (
            record_id, res["objectiveScore"], res["subjectiveScore"], res["totalScore"]))

print("\n========== 演示参数速查表（照着填 Knife4j） ==========")
print("① 手工组卷 questionId: %d 和 %d (各5分, totalScore=10)" % (qids[0], qids[1]))
print("② 查试卷详情 id: 用①返回的试卷ID")
print("③ 开始考试 paperId: %d (已发布)" % manual_id)
print("④ 交卷 recordId: 用③返回的记录ID; questionId: %d 和 %d, studentAnswer 都填 A" % (qids[0], qids[1]))
print("=====================================================")
