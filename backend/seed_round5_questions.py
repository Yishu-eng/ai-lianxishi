# -*- coding: utf-8 -*-
"""第五批题库扩充（幂等）：新增 20 道真题，补齐判断/简答题的难度缺口。
当前分布缺口：判断题中等仅 4 道、困难 0 道；简答题只有困难 9 道，缺简单/中等。
本批：判断题中等 4 + 困难 3，简答题简单 4 + 中等 4，单选/多选各补 2 道，覆盖 12 个知识点。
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
    # ===== 判断题 中等（补 4）=====
    ("变量与类型", 3, 2, "Java 中 int 类型的取值范围比 long 类型更大。", [], "错",
     "long 为 8 字节，范围远大于 4 字节的 int。", 5),
    ("异常与集合", 3, 2, "ArrayList 底层基于数组实现，随机访问效率高于 LinkedList。", [], "对",
     "ArrayList 基于动态数组，按下标随机访问为 O(1)；LinkedList 基于链表，随机访问为 O(n)。", 5),
    ("自动配置", 3, 2, "@SpringBootApplication 注解等价于 @Configuration、@EnableAutoConfiguration 与 @ComponentScan 的组合。", [], "对",
     "@SpringBootApplication 是组合注解，包含配置类、自动配置与组件扫描三个核心注解。", 5),
    ("事务与锁", 3, 2, "MySQL InnoDB 存储引擎默认的事务隔离级别是读未提交（Read Uncommitted）。", [], "错",
     "InnoDB 默认隔离级别是可重复读（Repeatable Read），不是读未提交。", 5),

    # ===== 判断题 困难（原 0 道，补 3）=====
    ("事务管理", 3, 3, "在 Spring 中，同一类内部方法 A 调用方法 B，即使 B 标注了 @Transactional，B 的事务也会生效。", [], "错",
     "Spring 声明式事务基于 AOP 代理，同类内部调用绕过代理，事务注解不生效。", 5),
    ("索引与优化", 3, 3, "为查询条件建立联合索引 (a,b) 后，仅以 b 作为条件的查询也能高效使用该索引。", [], "错",
     "B+ 树联合索引遵循最左前缀原则，缺少最左列 a 时无法有效利用 (a,b) 索引。", 5),
    ("事务与锁", 3, 3, "InnoDB 中，事务隔离级别为可重复读时，普通的 SELECT 快照读不会加行锁。", [], "对",
     "可重复读下的普通 SELECT 为一致性非锁定读（快照读），通过 MVCC 实现，不加行锁；当前读才加锁。", 5),

    # ===== 简答题 简单（原 0 道，补 4）=====
    ("变量与类型", 4, 1, "简述 Java 中 == 与 equals() 的区别。", [],
     "== 比较基本类型的值或引用类型的地址；equals 比较对象内容，默认继承 Object 的实现也是比较地址，需重写才比较内容",
     "== 对基本类型比较数值，对引用类型比较对象地址；equals 是 Object 的方法，默认同样比较地址，String、Integer 等已重写为比较内容。", 10),
    ("组件与路由", 4, 1, "简述 Vue 中 v-if 与 v-show 的区别。", [],
     "v-if 条件为假时不渲染节点，切换开销大；v-show 通过 CSS display 控制显隐，节点始终存在，切换开销小",
     "v-if 是真正的条件渲染，运行时增删 DOM 节点，适合条件很少改变的场景；v-show 始终渲染节点，仅切换 display 样式，适合频繁切换。", 10),
    ("RESTful 接口", 4, 1, "简述 HTTP 中 GET 与 POST 请求的主要区别。", [],
     "GET 用于查询、参数在 URL、通常幂等可缓存；POST 用于提交、参数在请求体、非幂等不可缓存",
     "GET 语义是获取资源，参数附加在 URL 查询串，可缓存、可收藏、有长度限制，应当是安全且幂等的；POST 语义是提交数据，参数在请求体，不缓存，通常不幂等。", 10),
    ("ECharts 图表", 4, 1, "简述 ECharts 中 option 配置项里 series 与 xAxis 的作用。", [],
     "series 定义数据系列及图表类型；xAxis 定义横轴的类目或数值轴及其显示样式",
     "series 是图表的核心，描述数据序列、图表类型（如 bar/line/pie）及数据；xAxis 定义横坐标轴，指定类目数据或数值范围及刻度、标签等样式。", 10),

    # ===== 简答题 中等（原 0 道，补 4）=====
    ("面向对象", 4, 2, "简述 Java 中重载（Overload）与重写（Override）的区别。", [],
     "重载在同一类中方法名相同参数不同，编译期多态；重写是子类覆盖父类同签名方法，运行期多态，需满足里氏替换",
     "重载发生在同一类，方法名相同但参数列表不同，属于编译期静态多态；重写发生在父子类之间，子类重新实现父类同签名方法，方法名参数返回值兼容，属于运行期动态多态。", 10),
    ("SQL 查询", 4, 2, "简述 SQL 中 WHERE 与 HAVING 子句的区别。", [],
     "WHERE 在分组前过滤行，不能使用聚合函数；HAVING 在分组后过滤组，可以使用聚合函数",
     "WHERE 作用于分组前的原始记录，不能使用聚合函数；HAVING 作用于 GROUP BY 之后的分组结果，常配合 COUNT、SUM 等聚合函数过滤分组。", 10),
    ("状态管理", 4, 2, "简述 Vue 中 ref 与 reactive 的区别及适用场景。", [],
     "ref 用于基本类型，通过 .value 访问；reactive 用于对象，直接访问属性。ref 也可包对象，reactive 解构会丢失响应性",
     "ref 可接受任意类型，对基本类型通过 .value 读写，模板中自动解包；reactive 只接受对象，直接访问属性，但解构或整体替换会丢失响应性。一般基本类型用 ref，复杂对象用 reactive。", 10),
    ("异常与集合", 4, 2, "简述 HashMap 与 Hashtable 的主要区别。", [],
     "HashMap 线程不安全、允许 null 键值；Hashtable 线程安全、不允许 null 键值，性能较低",
     "HashMap 非线程安全，允许一个 null 键和多个 null 值，性能较高；Hashtable 方法加 synchronized 线程安全，不允许 null 键和 null 值，已被 ConcurrentHashMap 取代。", 10),

    # ===== 单选/多选各补 2，覆盖剩余知识点 =====
    ("SQL 查询", 1, 2, "SQL 查询中，用于统计每个分组记录数的聚合函数是？",
     [{"key":"A","text":"SUM()"},{"key":"B","text":"COUNT()"},{"key":"C","text":"AVG()"},{"key":"D","text":"MAX()"}],
     "B", "COUNT() 统计行数；SUM 求和、AVG 求平均、MAX 求最大值。", 5),
    ("索引与优化", 1, 3, "下列关于数据库索引的说法，正确的是？",
     [{"key":"A","text":"索引越多查询一定越快"},{"key":"B","text":"索引会降低插入更新性能"},
      {"key":"C","text":"索引对 ORDER BY 无效"},{"key":"D","text":"主键不能建索引"}],
     "B", "索引以空间和维护成本换取查询速度，会拖慢写操作；过多索引反而浪费空间并降低更新性能。", 5),
    ("组件与路由", 2, 2, "下列关于 Vue Router 路由守卫的说法，正确的有？",
     [{"key":"A","text":"beforeEach 是全局前置守卫"},{"key":"B","text":"beforeEnter 是路由独享守卫"},
      {"key":"C","text":"beforeRouteEnter 是组件内守卫"},{"key":"D","text":"路由守卫不能异步执行"}],
     "ABC", "Vue Router 提供全局、路由独享、组件内三类守卫，均支持通过 next 或返回 Promise 异步控制导航。", 5),
    ("状态管理", 2, 3, "下列关于 Pinia 的说法，正确的有？",
     [{"key":"A","text":"Pinia 是 Vue 3 推荐的状态管理库"},{"key":"B","text":"Pinia 中不再需要 mutations"},
      {"key":"C","text":"Pinia 的 store 通过 defineStore 定义"},{"key":"D","text":"Pinia 仅能用于 Vue 2"}],
     "ABC", "Pinia 是 Vue 3 官方推荐的状态管理库，用 defineStore 定义，去掉了 mutations，直接通过 action 修改状态。", 5),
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
