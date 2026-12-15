"""12.03 批次3 试卷管理测试：手工组卷 / 查重 / 总分校验 / 比例随机抽题 / 发布删除 / 分页
所有数据均为虚构测试数据，测试结束自动清理。"""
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
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")


created_papers = []
created_questions = []


def prepare_questions():
    """每个难度各 10 道，共 30 道，作为抽题题库"""
    for difficulty in (1, 2, 3):
        for i in range(1, 11):
            q = {
                "categoryId": 1,
                "title": "测试试卷题-难度%d-%02d" % (difficulty, i),
                "type": 1,
                "difficulty": difficulty,
                "optionsJson": '[{"key":"A","text":"选项A"}]',
                "answer": "A",
                "analysis": "测试解析",
                "score": 5,
            }
            s, r = call("POST", "/api/question", q)
            assert r.get("code") == 200, "准备题目失败: %s" % r
            created_questions.append({"id": r["data"], "difficulty": difficulty})
    print("准备题库：每个难度 10 道，共", len(created_questions), "道")


def detail(paper_id):
    s, r = call("GET", "/api/paper/%s" % paper_id)
    assert r.get("code") == 200, "查询详情失败: %s" % r
    return r["data"]


def total_papers():
    s, r = call("GET", "/api/paper/list", params={"pageNum": 1, "pageSize": 1})
    return r["data"]["total"]


try:
    print("=" * 64)
    prepare_questions()
    by_diff = {d: [q["id"] for q in created_questions if q["difficulty"] == d] for d in (1, 2, 3)}

    print("\nTC1 手工组卷：4 道题每题 5 分，设定总分 20")
    before = total_papers()
    body = {
        "name": "测试试卷-手工组卷",
        "totalScore": 20,
        "items": [{"questionId": qid, "score": 5} for qid in by_diff[1][:4]],
    }
    s, r = call("POST", "/api/paper/manual", body)
    assert r.get("code") == 200, "手工组卷失败: %s" % r
    pid1 = r["data"]
    created_papers.append(pid1)
    d = detail(pid1)
    scores = [q["score"] for q in d["questions"]]
    print("HTTP", s, "| 试卷ID", pid1, "| 题数", d["questionCount"], "| 总分", d["totalScore"],
          "| 明细分值", scores, "| 题号", [q["sortOrder"] for q in d["questions"]])
    assert d["questionCount"] == 4 and sum(scores) == 20
    assert [q["sortOrder"] for q in d["questions"]] == [1, 2, 3, 4]
    assert total_papers() == before + 1

    print("\nTC2 重复题目拦截：同一道题出现两次")
    qid = by_diff[1][0]
    body = {
        "name": "测试试卷-重复题",
        "totalScore": 20,
        "items": [{"questionId": qid, "score": 10}, {"questionId": qid, "score": 10}],
    }
    s, r = call("POST", "/api/paper/manual", body)
    print("HTTP", s, "| code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200 and "重复" in r.get("message", "")
    assert total_papers() == before + 1, "被拒绝的请求不应落库"

    print("\nTC3 总分校验拦截：4 道题分值 5+5+5+6=21，设定总分 20")
    body = {
        "name": "测试试卷-总分不符",
        "totalScore": 20,
        "items": [
            {"questionId": by_diff[1][0], "score": 5},
            {"questionId": by_diff[1][1], "score": 5},
            {"questionId": by_diff[1][2], "score": 5},
            {"questionId": by_diff[1][3], "score": 6},
        ],
    }
    s, r = call("POST", "/api/paper/manual", body)
    print("HTTP", s, "| code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200 and "总分校验失败" in r.get("message", "")
    assert total_papers() == before + 1, "总分不符的请求不应落库"

    print("\nTC4 按比例随机抽题：权重 5:3:2，共 10 题 100 分")
    body = {"name": "测试试卷-随机抽题", "totalScore": 100, "count": 10,
            "easyRatio": 5, "mediumRatio": 3, "hardRatio": 2}
    s, r = call("POST", "/api/paper/random", body)
    assert r.get("code") == 200, "随机抽题失败: %s" % r
    pid2 = r["data"]
    created_papers.append(pid2)
    d = detail(pid2)
    qs = d["questions"]
    ids = [q["questionId"] for q in qs]
    dist = {lv: sum(1 for q in qs if q["difficulty"] == lv) for lv in (1, 2, 3)}
    print("HTTP", s, "| 试卷ID", pid2, "| 题数", len(qs), "| 去重后", len(set(ids)),
          "| 难度分布", dist, "| 分值合计", sum(q["score"] for q in qs))
    assert len(qs) == 10 and len(set(ids)) == 10, "抽题出现重复"
    assert dist == {1: 5, 2: 3, 3: 2}, "比例分配不对"
    assert sum(q["score"] for q in qs) == 100, "总分偏差不为0"

    print("\nTC5 非整除总分：101 分 / 10 题，验证整数分配无浮点误差")
    body = {"name": "测试试卷-非整除总分", "totalScore": 101, "count": 10,
            "easyRatio": 5, "mediumRatio": 3, "hardRatio": 2}
    s, r = call("POST", "/api/paper/random", body)
    assert r.get("code") == 200, "非整除组卷失败: %s" % r
    pid3 = r["data"]
    created_papers.append(pid3)
    qs = detail(pid3)["questions"]
    print("每题分值", [q["score"] for q in qs], "| 合计", sum(q["score"] for q in qs))
    assert sum(q["score"] for q in qs) == 101
    assert all(isinstance(q["score"], int) for q in qs), "出现非整数分值"

    print("\nTC6 题库不足拦截：要抽 200 题全为简单题（题库简单题仅 30 道，必然不足）")
    body = {"name": "测试试卷-题量不足", "totalScore": 1000, "count": 200,
            "easyRatio": 10, "mediumRatio": 0, "hardRatio": 0}
    s, r = call("POST", "/api/paper/random", body)
    print("HTTP", s, "| code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200 and "不足" in r.get("message", "")
    assert total_papers() == before + 3, "失败的组卷不应落库"

    print("\nTC7 发布试卷与重复发布拦截")
    s, r = call("PUT", "/api/paper/%s/publish" % pid1)
    print("发布 HTTP", s, "| code", r.get("code"), "| 状态", detail(pid1)["status"])
    assert r.get("code") == 200 and detail(pid1)["status"] == 1
    s, r = call("PUT", "/api/paper/%s/publish" % pid1)
    print("重复发布 HTTP", s, "| code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200 and "已发布" in r.get("message", "")

    print("\nTC8 删除试卷：删除后详情应查不到，关联明细一并清除")
    s, r = call("DELETE", "/api/paper/%s" % pid2)
    assert r.get("code") == 200
    created_papers.remove(pid2)
    s, r = call("GET", "/api/paper/%s" % pid2)
    print("删除后查询 HTTP", s, "| code", r.get("code"), "| message", r.get("message"))
    assert r.get("code") != 200

    print("\nTC9 分页与状态筛选")
    s, r = call("GET", "/api/paper/list", params={"pageNum": 1, "pageSize": 2, "status": 1})
    page = r["data"]
    print("已发布试卷 total", page["total"], "| 当页", len(page["records"]),
          "| size", page["size"], "| 状态集合", set(x["status"] for x in page["records"]))
    assert page["size"] == 2 and all(x["status"] == 1 for x in page["records"])
    s, r = call("GET", "/api/paper/list", params={"pageNum": 0, "pageSize": 999})
    print("边界参数 size", r["data"]["size"])
    assert r["data"]["size"] <= 200

finally:
    print("\n清理：删除本次创建的试卷与题目")
    for pid in created_papers:
        call("DELETE", "/api/paper/%s" % pid)
    for q in created_questions:
        call("DELETE", "/api/question/%s" % q["id"])
    print("清理完成：试卷", len(created_papers), "份，题目", len(created_questions), "道")
    print("当前试卷总数:", total_papers())

print("\n" + "=" * 64)
print("全部 9 个用例通过")
