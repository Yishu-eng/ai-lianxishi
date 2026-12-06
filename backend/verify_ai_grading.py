# -*- coding: utf-8 -*-
"""端到端验证：真题组卷 → 发布 → 开考 → 交卷（含主观题 AI 判卷）→ 结果。"""
import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8080/api"


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body else None
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"code": e.code, "message": e.read().decode("utf-8")[:200]}


# 1. 登录老师拿 token
r = call("POST", "/auth/login", {"username": "teacher", "password": "123456"})
token = r["data"]["token"]
print("1. 登录成功，引擎:", call("GET", "/exam/grading-engine")["data"])

# 2. 真实题目手工组卷：2 道客观 + 1 道简答（主观题）
# 418=B(常量final), 421=A(三大特性), 424=简答(重载重写)
r = call("POST", "/paper/manual", {
    "name": "【真题】AI判卷验证卷",
    "totalScore": 20,
    "items": [
        {"questionId": 418, "score": 5},
        {"questionId": 421, "score": 5},
        {"questionId": 424, "score": 10},
    ]
}, token)
print("2. 组卷:", r.get("code"), r.get("message"))
paper_id = r["data"]

# 3. 发布试卷
r = call("PUT", "/paper/%s/publish" % paper_id, token=token)
print("3. 发布:", r.get("code"), r.get("message"))

# 4. 开始考试
r = call("POST", "/exam/start", {
    "paperId": paper_id, "studentName": "AI判卷验证考生", "durationMinutes": 60
}, token)
print("4. 开考:", r.get("code"), "recordId=", r.get("data"))
record_id = r["data"]

# 5. 交卷：客观题全对，主观题用「意思对但表述不同」的答案测试语义判卷
r = call("POST", "/exam/submit", {
    "recordId": record_id,
    "answers": [
        {"questionId": 418, "studentAnswer": "B"},
        {"questionId": 421, "studentAnswer": "A"},
        {"questionId": 424, "studentAnswer": "重载是同一个类里方法名一样但参数不一样，编译期就确定了；重写是子类把父类的方法重新写一遍，签名相同，运行期才决定调用哪个。"},
    ]
}, token)
print("5. 交卷:", r.get("code"), r.get("message"))
if r.get("code") == 200:
    d = r["data"]
    print("   总分:", d["totalScore"], " 客观:", d["objectiveScore"], " 主观:", d["subjectiveScore"])
    for it in d["details"]:
        print("   -", it["questionId"], "得分", it["score"], "/", it["maxScore"],
              "引擎", it.get("engine"), "评语:", it["comment"])
else:
    print("   失败详情:", r)
