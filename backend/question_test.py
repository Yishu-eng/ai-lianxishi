"""12.02 批次2下半 题目管理测试：分页 + 多条件筛选"""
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
        return e.code, e.read().decode("utf-8")

print("=" * 60)
print("准备：插入 15 道测试题（不同分类/题型/难度）")
created = []
for i in range(15):
    q = {
        "categoryId": (i % 3) + 1,
        "title": ("测试题目%02d-向量检索" if i % 2 == 0 else "测试题目%02d-链表操作") % i,
        "type": (i % 4) + 1,
        "difficulty": (i % 3) + 1,
        "optionsJson": '[{"key":"A","text":"选项A"}]',
        "answer": "A",
        "analysis": "测试解析",
        "score": 5,
    }
    s, r = call("POST", "/api/question", q)
    if r.get("code") == 200:
        created.append(r["data"])
print("插入成功:", len(created), "道")

print("\nTC1 分页查询 pageNum=1 pageSize=5")
s, r = call("GET", "/api/question/list", params={"pageNum": 1, "pageSize": 5})
d = r["data"]
print("HTTP", s, "| total", d["total"], "| 当页条数", len(d["records"]), "| pages", d["pages"])
assert len(d["records"]) == 5, "分页没生效！返回了全量"
assert d["total"] >= 15

print("\nTC2 分页查询 pageNum=2 pageSize=5（验证翻页数据不同）")
s, r2 = call("GET", "/api/question/list", params={"pageNum": 2, "pageSize": 5})
ids1 = [x["id"] for x in d["records"]]
ids2 = [x["id"] for x in r2["data"]["records"]]
print("第1页IDs", ids1, "| 第2页IDs", ids2)
assert not set(ids1) & set(ids2), "两页数据重复，分页有问题"

print("\nTC3 按分类筛选 categoryId=1")
s, r = call("GET", "/api/question/list", params={"categoryId": 1, "pageSize": 50})
recs = r["data"]["records"]
print("返回", len(recs), "道 | 分类IDs", set(x["categoryId"] for x in recs))
assert recs and all(x["categoryId"] == 1 for x in recs)

print("\nTC4 按题型+难度组合筛选 type=1 difficulty=2")
s, r = call("GET", "/api/question/list", params={"type": 1, "difficulty": 2, "pageSize": 50})
recs = r["data"]["records"]
print("返回", len(recs), "道 | (type,difficulty)", [(x["type"], x["difficulty"]) for x in recs])
assert all(x["type"] == 1 and x["difficulty"] == 2 for x in recs)

print("\nTC5 关键词模糊搜索 keyword=向量")
s, r = call("GET", "/api/question/list", params={"keyword": "向量", "pageSize": 50})
recs = r["data"]["records"]
print("返回", len(recs), "道 | 标题样例", [x["title"] for x in recs[:3]])
assert recs and all("向量" in x["title"] for x in recs)

print("\nTC6 边界：pageNum=0 pageSize=999 应被保护")
s, r = call("GET", "/api/question/list", params={"pageNum": 0, "pageSize": 999})
print("返回", len(r["data"]["records"]), "道 | size", r["data"]["size"])
assert r["data"]["size"] <= 200

print("\n清理：删除测试题")
for qid in created:
    call("DELETE", "/api/question/%s" % qid)
s, r = call("GET", "/api/question/list", params={"pageSize": 5})
print("清理后 total:", r["data"]["total"])

print("\n" + "=" * 60)
print("全部 6 个用例通过 ✓")
