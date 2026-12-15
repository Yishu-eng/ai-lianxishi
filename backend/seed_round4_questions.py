# -*- coding: utf-8 -*-
"""第四批题库扩充（幂等）：新增 24 道真题，重点补齐多选题与困难单选缺口。
- 简单多选当前 0 道，本批补 8 道
- 中等多选补 4 道、困难多选补 4 道、困难单选补 8 道
覆盖异常与集合、自动配置、事务等薄弱知识点。
运行前确保后端 8080 已启动；导入后用老师账号（123456）刷新统计缓存。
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
    # ===== 简单多选（原 0 道，补 8 道）=====
    ("变量与类型", 2, 1, "下列属于 Java 基本数据类型的有？",
     [{"key":"A","text":"byte"},{"key":"B","text":"short"},{"key":"C","text":"int"},{"key":"D","text":"long"}],
     "ABCD", "Java 八种基本类型包含 byte、short、int、long、float、double、char、boolean。", 5),
    ("面向对象", 2, 1, "面向对象的基本特征包括？",
     [{"key":"A","text":"封装"},{"key":"B","text":"继承"},{"key":"C","text":"多态"},{"key":"D","text":"面向过程"}],
     "ABC", "面向对象三大特性是封装、继承、多态；面向过程是另一种编程范式，不属于面向对象特征。", 5),
    ("异常与集合", 2, 1, "下列属于 Java 集合框架中 List 接口实现类的有？",
     [{"key":"A","text":"ArrayList"},{"key":"B","text":"LinkedList"},{"key":"C","text":"Vector"},{"key":"D","text":"HashMap"}],
     "ABC", "ArrayList、LinkedList、Vector 都实现 List；HashMap 实现的是 Map 接口。", 5),
    ("自动配置", 2, 1, "Spring Boot 应用的配置文件可以有哪些格式？",
     [{"key":"A","text":"application.properties"},{"key":"B","text":"application.yml"},
      {"key":"C","text":"application.yaml"},{"key":"D","text":"application.json"}],
     "ABC", "Spring Boot 支持 properties、yml、yaml 三种配置文件格式，不直接支持 json 作为主配置。", 5),
    ("RESTful 接口", 2, 1, "下列关于 HTTP GET 请求的说法正确的有？",
     [{"key":"A","text":"通常用于查询资源"},{"key":"B","text":"参数可放在 URL 查询串中"},
      {"key":"C","text":"一般认为是幂等的"},{"key":"D","text":"请求体必须携带 JSON"}],
     "ABC", "GET 用于查询、参数常放查询串、具备幂等性；GET 请求通常不带请求体。", 5),
    ("SQL 查询", 2, 1, "下列 SQL 语句属于数据查询语言（DQL）的有？",
     [{"key":"A","text":"SELECT"},{"key":"B","text":"SELECT ... WHERE"},
      {"key":"C","text":"SELECT ... ORDER BY"},{"key":"D","text":"INSERT"}],
     "ABC", "SELECT 及其搭配 WHERE、ORDER BY 都属于查询；INSERT 属于数据操作语言 DML。", 5),
    ("组件与路由", 2, 1, "Vue Router 中定义路由时常用的配置项有？",
     [{"key":"A","text":"path"},{"key":"B","text":"component"},{"key":"C","text":"name"},{"key":"D","text":"table"}],
     "ABC", "路由配置常用 path、component、name；table 不是路由配置项。", 5),
    ("状态管理", 2, 1, "Vuex / Pinia 中 store 通常包含哪些核心概念？",
     [{"key":"A","text":"state"},{"key":"B","text":"getters"},{"key":"C","text":"actions"},{"key":"D","text":"template"}],
     "ABC", "状态管理库核心是 state、getters、actions（Pinia 中 mutation 并入 actions）；template 属于组件模板。", 5),

    # ===== 中等多选（原 3 道，补 4 道）=====
    ("异常与集合", 2, 2, "关于 Java 异常，下列说法正确的有？",
     [{"key":"A","text":"Error 和 Exception 都继承 Throwable"},
      {"key":"B","text":"RuntimeException 是非受检异常"},
      {"key":"C","text":"finally 块通常会执行"},
      {"key":"D","text":"try 块必须有 catch 才能编译"}],
     "ABC", "Throwable 派生 Error 与 Exception； RuntimeException 非受检；finally 通常执行；try 可只配 finally。", 5),
    ("事务管理", 2, 2, "数据库事务的 ACID 特性包括？",
     [{"key":"A","text":"原子性 Atomicity"},{"key":"B","text":"一致性 Consistency"},
      {"key":"C","text":"隔离性 Isolation"},{"key":"D","text":"持久性 Durability"}],
     "ABCD", "ACID 即原子性、一致性、隔离性、持久性，是事务的四个基本特性。", 5),
    ("索引与优化", 2, 2, "下列关于 MySQL 索引的说法正确的有？",
     [{"key":"A","text":"索引能加速查询"},{"key":"B","text":"索引会降低写入速度"},
      {"key":"C","text":"InnoDB 默认使用 B+ 树索引"},{"key":"D","text":"索引越多越好"}],
     "ABC", "索引加速查询但增加写入维护成本；InnoDB 使用 B+ 树；索引并非越多越好。", 5),
    ("事务与锁", 2, 2, "MySQL InnoDB 常见的锁类型有？",
     [{"key":"A","text":"共享锁 S"},{"key":"B","text":"排他锁 X"},
      {"key":"C","text":"意向锁"},{"key":"D","text":"表级心想锁"}],
     "ABC", "InnoDB 支持共享锁、排他锁以及意向共享/意向排他锁；D 为干扰项。", 5),

    # ===== 困难多选（原 6 道，补 4 道）=====
    ("面向对象", 2, 3, "关于 Java 方法重写（Override）与重载（Overload），说法正确的有？",
     [{"key":"A","text":"重写发生在父子类之间"},{"key":"B","text":"重载发生在同一类中"},
      {"key":"C","text":"重写要求方法签名一致"},{"key":"D","text":"重载必须改变返回值类型"}],
     "ABC", "重写是子类覆盖父类同签名方法；重载是同类同名不同参数；重载不能仅靠返回值区分。", 5),
    ("自动配置", 2, 3, "Spring Boot 条件注解中，属于按 Bean 存在与否装配的有？",
     [{"key":"A","text":"@ConditionalOnBean"},{"key":"B","text":"@ConditionalOnMissingBean"},
      {"key":"C","text":"@ConditionalOnClass"},{"key":"D","text":"@ConditionalOnProperty"}],
     "AB", "@ConditionalOnBean / @ConditionalOnMissingBean 按 Bean 是否存在装配；OnClass 按类、OnProperty 按配置属性。", 5),
    ("RESTful 接口", 2, 3, "关于 HTTP 状态码，下列配对正确的有？",
     [{"key":"A","text":"200 - 请求成功"},{"key":"B","text":"401 - 未认证"},
      {"key":"C","text":"403 - 禁止访问"},{"key":"D","text":"500 - 资源不存在"}],
     "ABC", "200 成功、401 未认证、403 禁止、500 服务器内部错误；404 才表示资源不存在。", 5),
    ("ECharts 图表", 2, 3, "ECharts 中配置图表时，属于系列（series）可用类型的有？",
     [{"key":"A","text":"pie"},{"key":"B","text":"bar"},{"key":"C","text":"line"},{"key":"D","text":"form"}],
     "ABC", "pie、bar、line 都是 ECharts 系列类型；form 不是图表类型。", 5),

    # ===== 困难单选（原 8 道，补 8 道）=====
    ("变量与类型", 1, 3, "关于 Java 中 == 与 equals 的说法，正确的是？",
     [{"key":"A","text":"== 比较引用类型时比较的是地址"},
      {"key":"B","text":"equals 默认比较对象地址且不可重写"},
      {"key":"C","text":"String 用 == 比较内容一定正确"},
      {"key":"D","text":"基本类型不能用 == 比较"}],
     "A", "== 比较基本类型值、比较引用类型地址；equals 可被重写（如 String 按内容比较）；基本类型可用 ==。", 5),
    ("面向对象", 1, 3, "关于 Java 静态内部类（static nested class），正确的是？",
     [{"key":"A","text":"可以不依赖外部类实例被创建"},
      {"key":"B","text":"能直接访问外部类的非静态成员"},
      {"key":"C","text":"不能声明构造方法"},
      {"key":"D","text":"必须定义在方法内部"}],
     "A", "静态内部类通过 Outer.Inner 创建，不持有外部类引用，不能直接访问外部非静态成员；可有构造器。", 5),
    ("异常与集合", 1, 3, "HashMap 在扩容时，链表转红黑树的阈值条件是？",
     [{"key":"A","text":"链表长度达到 8 且数组容量不小于 64"},
      {"key":"B","text":"链表长度达到 16 即可"},
      {"key":"C","text":"只要链表长度达到 8 就转"},
      {"key":"D","text":"元素总数超过 100 才转"}],
     "A", "JDK8 中链表长度达到 8 且 table 容量 >=64 才树化；容量不足时优先扩容而非树化。", 5),
    ("自动配置", 1, 3, "@Transactional 标注的方法调用同类另一个 @Transactional 方法时，事务不生效的原因是？",
     [{"key":"A","text":"Spring AOP 代理在自调用时被绕过"},
      {"key":"B","text":"同类方法不能加事务注解"},
      {"key":"C","text":"内部方法默认只读"},
      {"key":"D","text":"事务传播行为默认为 NEVER"}],
     "A", "Spring 声明式事务基于 AOP 代理，同类内部方法调用不经过代理对象，因此注解失效。", 5),
    ("SQL 查询", 1, 3, "关于 SQL 中 WHERE 与 HAVING 的区别，正确的是？",
     [{"key":"A","text":"WHERE 在分组前过滤，HAVING 在分组后过滤"},
      {"key":"B","text":"HAVING 不能使用聚合函数"},
      {"key":"C","text":"WHERE 可以使用聚合函数"},
      {"key":"D","text":"两者完全等价"}],
     "A", "WHERE 作用于分组前的行，不能用聚合函数；HAVING 作用于分组后的组，可使用聚合函数。", 5),
    ("索引与优化", 1, 3, "复合索引 (a, b, c) 在下列哪个查询条件下最可能无法利用最左前缀？",
     [{"key":"A","text":"WHERE a = 1"},
      {"key":"B","text":"WHERE a = 1 AND b = 2"},
      {"key":"C","text":"WHERE b = 2 AND c = 3"},
      {"key":"D","text":"WHERE a = 1 AND c = 3"}],
     "C", "最左前缀要求从最左列 a 开始；跳过 a 直接用 b、c 无法利用该复合索引。", 5),
    ("事务与锁", 1, 3, "MySQL InnoDB 默认的事务隔离级别是？",
     [{"key":"A","text":"读未提交 READ UNCOMMITTED"},
      {"key":"B","text":"读已提交 READ COMMITTED"},
      {"key":"C","text":"可重复读 REPEATABLE READ"},
      {"key":"D","text":"串行化 SERIALIZABLE"}],
     "C", "InnoDB 默认隔离级别是 REPEATABLE READ（可重复读），并通过 MVCC 与间隙锁解决幻读。", 5),
    ("状态管理", 1, 3, "在 Pinia 中，若要基于 state 计算派生值且带缓存，应使用？",
     [{"key":"A","text":"state"},{"key":"B","text":"getters"},
      {"key":"C","text":"actions"},{"key":"D","text":"plugins"}],
     "B", "Pinia 的 getters 等价于计算属性，会基于 state 派生值并缓存；actions 用于修改状态。", 5),
]


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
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
    # 收集已存在真题标题做幂等判断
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
        r = call("POST", "/stat/refresh", token=login["data"]["token"])
        print("统计缓存刷新:", r.get("code"), r.get("data"))


if __name__ == "__main__":
    main()
