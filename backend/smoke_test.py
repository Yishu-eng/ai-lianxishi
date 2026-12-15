"""12.01 批次2 功能冒烟测试：轮播图 CRUD + 分类树 + 缓存失效"""
import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8080"


def call(method, path, body=None, token=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


# 轮播图管理接口已加 teacher 权限，管理操作需带 token
_, _login = call("POST", "/api/auth/login", {"username": "teacher", "password": "123456"})
TOKEN = (_login.get("data") or {}).get("token") if isinstance(_login, dict) else None
assert TOKEN, "teacher 登录失败，无法执行管理用例"

print("=" * 60)
print("TC1 查询激活轮播图")
s, r = call("GET", "/api/banner/active")
print("HTTP", s, "| code", r.get("code"), "| 条数", len(r.get("data", [])))
assert r.get("code") == 200 and len(r["data"]) == 2

print("\nTC2 新增轮播图")
s, r = call("POST", "/api/banner", {"title": "smoke-test-banner", "imageUrl": "https://example.com/smoke.png", "status": 0}, token=TOKEN)
print("HTTP", s, "|", r)
new_id = r.get("data")
assert r.get("code") == 200 and new_id

print("\nTC3 查询验证新增生效（缓存应已失效，返回3条）")
s, r = call("GET", "/api/banner/active")
print("HTTP", s, "| 条数", len(r.get("data", [])))
assert len(r["data"]) == 3, "缓存失效失败！新增后仍返回旧数据"

print("\nTC4 更新轮播图（把 status 改为 1 禁用）")
s, r = call("PUT", "/api/banner", {"id": new_id, "title": "smoke-test-banner", "imageUrl": "https://example.com/smoke.png", "status": 1}, token=TOKEN)
print("HTTP", s, "|", r)
assert r.get("code") == 200

print("\nTC5 查询验证更新生效（应回到2条）")
s, r = call("GET", "/api/banner/active")
print("HTTP", s, "| 条数", len(r.get("data", [])))
assert len(r["data"]) == 2, "缓存失效失败！更新后仍返回旧数据"

print("\nTC6 创建三级分类树")
ids = []
for parent, name in [(0, "level1-root"), ("parent", "level2-child"), ("parent", "level3-grandchild")]:
    p = parent if parent == 0 else ids[-1]
    s, r = call("POST", "/api/category", {"parentId": p, "name": name, "sortOrder": len(ids)}, token=TOKEN)
    print(name, "HTTP", s, "|", r)
    assert r.get("code") == 200, r
    ids.append(r["data"])

print("\nTC7 查询分类树（验证三级嵌套）")
s, r = call("GET", "/api/category/tree")
print("HTTP", s, "|", json.dumps(r, ensure_ascii=False))
tree = r.get("data", [])
assert len(tree) >= 1
node = tree[0]
assert len(node.get("children", [])) >= 1, "第二级缺失"
assert len(node["children"][0].get("children", [])) >= 1, "第三级缺失"

print("\nTC8 删除有子节点的分类（应拒绝）")
s, r = call("DELETE", "/api/category/%s" % ids[0])
print("HTTP", s, "|", r)
assert r.get("code") == 500, "应该拒绝删除有子节点的分类"
assert "子分类" in r.get("message", "")

print("\nTC9 删除轮播图（清理测试数据）")
s, r = call("DELETE", "/api/banner/%s" % new_id, token=TOKEN)
print("HTTP", s, "|", r)
assert r.get("code") == 200

print("\nTC10 清理本次创建的三级分类树（从叶子往上删）")
for cid in reversed(ids):
    s, r = call("DELETE", "/api/category/%s" % cid, token=TOKEN)
    assert r.get("code") == 200, "清理分类 %s 失败: %s" % (cid, r)
print("清理完成，已删除分类", ids)

print("\n" + "=" * 60)
print("全部 10 个用例通过 ✓")
