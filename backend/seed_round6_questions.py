# -*- coding: utf-8 -*-
"""第六批题库扩充（幂等）：新增 20 道真题，补相对薄弱的题型难度格。
当前多选简单 7、判断困难 3、简答简单 4、简答中等 4，本批继续补强这几格，覆盖 12 个知识点。
运行前确保后端 8080 已启动；导入后用老师账号刷新统计缓存。
"""
import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8080/api"

CAT = {
    "变量与类型": 23, "面向对象": 24, "异常与集合": 25,
    "自动配置": 26, "RESTful 接口": 27, "事务管理": 28,
    "SQL 查询": 29, "索引与优化": 30, "事务与锁": 31,
    "组件与路由": 32, "状态管理": 33, "ECharts 图表": 34,
}

# 题型 1单选 2多选 3判断 4简答；难度 1简单 2中等 3困难
QUESTIONS = [
    # ===== 多选简单（补 4）=====
    ("变量与类型", 2, 1, "下列属于 Java 引用类型的有？",
     [{"key":"A","text":"数组"},{"key":"B","text":"类"},{"key":"C","text":"接口"},{"key":"D","text":"boolean"}],
     "ABC", "数组、类、接口都是引用类型；boolean 是基本类型。", 5),
    ("异常与集合", 2, 1, "下列集合类中，属于 Set 接口实现类的有？",
     [{"key":"A","text":"HashSet"},{"key":"B","text":"LinkedHashSet"},{"key":"C","text":"TreeSet"},{"key":"D","text":"ArrayList"}],
     "ABC", "HashSet、LinkedHashSet、TreeSet 实现 Set；ArrayList 实现 List。", 5),
    ("组件与路由", 2, 1, "下列关于 Vue 组件的说法，正确的有？",
     [{"key":"A","text":"组件可复用"},{"key":"B","text":"组件可有props接收父组件数据"},
      {"key":"C","text":"组件可有独立data"},{"key":"D","text":"组件不能有模板"}],
     "ABC", "Vue 组件是可复用单元，通过 props 接收数据、data 维护自身状态，必须有模板或渲染函数。", 5),
    ("ECharts 图表", 2, 1, "ECharts 中常见的图表类型包括？",
     [{"key":"A","text":"折线图 line"},{"key":"B","text":"柱状图 bar"},
      {"key":"C","text":"饼图 pie"},{"key":"D","text":"文本编辑器 text"}],
     "ABC", "ECharts 支持 line、bar、pie 等多种图表，text 不是图表类型。", 5),

    # ===== 判断困难（补 4）=====
    ("SQL 查询", 3, 3, "在 SQL 中，WHERE 子句中可以使用聚合函数作为过滤条件。", [], "错",
     "聚合函数不能用于 WHERE 子句，需放在 HAVING 中对分组结果过滤。", 5),
    ("索引与优化", 3, 3, "对字段建立 B+ 树索引后，以该字段为条件的 LIKE '%abc' 后缀模糊查询可以走索引。", [], "错",
     "LIKE 以通配符 % 开头时无法利用 B+ 树索引的最左前缀，会退化为全表扫描。", 5),
    ("事务管理", 3, 3, "Spring 中 @Transactional 的 propagation 属性默认值是 REQUIRED。", [], "对",
     "@Transactional 默认传播行为是 REQUIRED：存在事务则加入，否则新建事务。", 5),
    ("面向对象", 3, 3, "Java 中接口可以定义默认方法和静态方法，但不能定义私有方法。", [], "错",
     "Java 9 起接口支持 private 方法，用于复用默认/静态方法中的公共逻辑。", 5),

    # ===== 简答简单（补 4）=====
    ("异常与集合", 4, 1, "简述 Java 中 ArrayList 与 LinkedList 的主要区别。", [],
     "ArrayList 基于动态数组，随机访问快、增删慢；LinkedList 基于双向链表，增删快、随机访问慢",
     "ArrayList 底层是连续数组，按下标访问 O(1)，中间插入删除需移动元素；LinkedList 底层双向链表，插入删除 O(1)，随机访问需遍历为 O(n)。", 10),
    ("变量与类型", 4, 1, "简述 Java 中 final 关键字的作用。", [],
     "修饰变量不可重新赋值、修饰方法不可重写、修饰类不可被继承",
     "final 修饰变量表示其值一旦赋值不可更改；修饰方法表示子类不能重写；修饰类表示该类不能被继承。", 10),
    ("RESTful 接口", 4, 1, "简述 HTTP 状态码 200、404、500 的含义。", [],
     "200 请求成功；404 资源不存在；500 服务器内部错误",
     "200 表示请求被正常处理并返回结果；404 表示请求的资源在服务器上不存在；500 表示服务器在处理请求时发生内部错误。", 10),
    ("ECharts 图表", 4, 1, "简述 ECharts 中 legend、tooltip、xAxis 的作用。", [],
     "legend 图例用于切换系列；tooltip 提示框展示数据详情；xAxis 定义横轴",
     "legend 图例用于标识并切换数据系列；tooltip 在鼠标悬停时显示数据详情；xAxis 定义横轴类目或数值及其样式。", 10),

    # ===== 简答中等（补 4）=====
    ("自动配置", 4, 2, "简述 Spring Boot 自动配置的实现原理。", [],
     "通过 @EnableAutoConfiguration 加载 spring.factories 中的自动配置类，按条件注解装配 Bean",
     "Spring Boot 通过 @EnableAutoConfiguration 导入 AutoConfigurationImportSelector，读取 META-INF/spring.factories 中的候选配置类，再依据 @Conditional 系列条件注解（如 @ConditionalOnClass、@ConditionalOnMissingBean）按需装配 Bean。", 10),
    ("事务管理", 4, 2, "简述 Spring 事务的传播行为 REQUIRED 与 REQUIRES_NEW 的区别。", [],
     "REQUIRED 加入当前事务或新建；REQUIRES_NEW 总是挂起当前事务并新建独立事务",
     "REQUIRED 是默认值：若当前存在事务则加入，否则新建；REQUIRES_NEW 无论当前是否有事务都挂起原事务并创建一个新事务，新事务独立提交或回滚。", 10),
    ("SQL 查询", 4, 2, "简述 INNER JOIN 与 LEFT JOIN 的区别。", [],
     "INNER JOIN 只返回两表匹配的行；LEFT JOIN 返回左表全部行，右表无匹配则置 NULL",
     "INNER JOIN 仅返回两表中满足连接条件的匹配行；LEFT JOIN 返回左表所有行，右表无匹配时对应列填 NULL，适合保留主表完整数据。", 10),
    ("组件与路由", 4, 2, "简述 Vue Router 中 params 与 query 传参的区别。", [],
     "params 是路径的一部分需占位符定义；query 是 URL 后的查询串键值对",
     "params 通过路由路径中的动态段（如 /user/:id）传递，是路径组成部分；query 以 ?key=value 形式附加在 URL 后，类似查询字符串，不需在路径中占位。", 10),

    # ===== 单选/判断各补 2，覆盖剩余知识点 =====
    ("事务与锁", 1, 2, "MySQL InnoDB 中，事务隔离级别从低到高顺序正确的是？",
     [{"key":"A","text":"读未提交<读已提交<可重复读<串行化"},
      {"key":"B","text":"读已提交<读未提交<串行化<可重复读"},
      {"key":"C","text":"可重复读<读已提交<读未提交<串行化"},
      {"key":"D","text":"串行化<可重复读<读已提交<读未提交"}],
     "A", "隔离级别由低到高：读未提交、读已提交、可重复读、串行化，隔离性越强并发性能越低。", 5),
    ("状态管理", 1, 2, "在 Pinia 中，修改 store 状态的推荐方式是？",
     [{"key":"A","text":"直接修改 state 属性或通过 action"},{"key":"B","text":"必须通过 mutation"},
      {"key":"C","text":"只能通过 getter"},{"key":"D","text":"不能直接修改"}],
     "A", "Pinia 去掉了 Vuex 的 mutation，可直接修改 state 或在 action 中修改。", 5),
]


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json; charset=utf-8"} if data else {}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except Exception:
            return {"code": e.code}


def main():
    existing = set()
    page = 1
    while True:
        r = call("GET", f"/question/list?keyword=%E7%9C%9F%E9%A2%98&pageNum={page}&pageSize=100")
        rows = (r.get("data") or {}).get("records", [])
        for q in rows:
            existing.add(q.get("title", ""))
        if not rows or page >= (r.get("data") or {}).get("pages", 1):
            break
        page += 1
    print("已存在真题:", len(existing))

    added = skipped = failed = 0
    for cat_name, qtype, diff, title, options, answer, analysis, score in QUESTIONS:
        full = "【真题】" + title
        if full in existing:
            skipped += 1
            continue
        body = {
            "categoryId": CAT[cat_name], "title": full, "type": qtype,
            "difficulty": diff, "optionsJson": json.dumps(options, ensure_ascii=False),
            "answer": answer, "analysis": analysis, "score": score,
        }
        r = call("POST", "/question", body)
        if r.get("code") == 200:
            added += 1
        else:
            failed += 1
            print("新增失败:", title, r.get("message"))
    print("新增: %d  跳过: %d  失败: %d  本批共: %d" % (added, skipped, failed, len(QUESTIONS)))

    login = call("POST", "/auth/login", {"username": "teacher", "password": "123456"})
    if login.get("code") == 200:
        tok = login["data"]["token"]
        call("POST", "/stat/refresh", token=tok)
        print("统计缓存已刷新")
    else:
        print("刷新缓存失败:", login.get("message"))


if __name__ == "__main__":
    main()
