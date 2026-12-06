"""前端演示数据初始化（幂等）：造真实知识点分类。
题目归类通过 seed_categories.sql 直接执行（后端暂无题目更新接口）。
重复运行不会产生重复数据。运行前确保后端 8080 已启动。
"""
import json
import urllib.request
import urllib.error
import urllib.parse

BASE = "http://127.0.0.1:8080"


def call(method, path, body=None, params=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")


# ---------- 1. 知识点分类（两级） ----------
KNOWLEDGE = {
    "Java 基础": ["变量与类型", "面向对象", "异常与集合"],
    "Spring Boot": ["自动配置", "RESTful 接口", "事务管理"],
    "数据库": ["SQL 查询", "索引与优化", "事务与锁"],
    "前端 Vue3": ["组件与路由", "状态管理", "ECharts 图表"],
}
s, r = call("GET", "/api/category/tree")
existing = set()
def walk(nodes):
    for n in nodes:
        existing.add(n["name"])
        walk(n.get("children") or [])
if r.get("code") == 200:
    walk(r["data"])

cat_ids = {}
for parent, children in KNOWLEDGE.items():
    if parent not in existing:
        s, r = call("POST", "/api/category", {"parentId": 0, "name": parent, "sortOrder": 0})
        assert r.get("code") == 200, ("造父分类失败", parent, r)
    # 重新取树拿 id
    s, r = call("GET", "/api/category/tree")
    def find(nodes, name):
        for n in nodes:
            if n["name"] == name: return n["id"]
            sub = find(n.get("children") or [], name)
            if sub: return sub
        return None
    pid = find(r["data"], parent)
    cat_ids[parent] = pid
    for child in children:
        if child not in existing:
            s, r = call("POST", "/api/category", {"parentId": pid, "name": child, "sortOrder": 0})
            assert r.get("code") == 200, ("造子分类失败", child, r)
print("知识点分类就绪:", list(cat_ids.keys()))

# ---------- 2. 给演示题归类（后端无更新接口，用 SQL 直接做，见 seed_categories.sql） ----------
s, r = call("GET", "/api/question/list", params={"keyword": "演示题", "pageSize": 200})
questions = r["data"]["records"] if r.get("code") == 200 else []
print("演示题共 %d 道（归属见 seed_categories.sql）" % len(questions))

# ---------- 3. 用已有考试记录产生错题/掌握度数据 ----------
# 现有 exam_answer 表已有 42 条作答，其中约 20 条错误，统计量足够，无需再造。
s, r = call("GET", "/api/stat/knowledge-mastery")
print("知识点掌握度:", r.get("data"))
s, r = call("GET", "/api/stat/knowledge-distribution")
print("知识点分布:", r.get("data"))
print("\n>>> 前端演示数据准备完成")
