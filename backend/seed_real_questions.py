# -*- coding: utf-8 -*-
"""真实题库导入脚本（幂等）：导入 Java/Spring/数据库/Vue3 真题，替换演示题。
通过后端 API 导入，重复运行不会产生重复数据。运行前确保后端 8080 已启动。
"""
import json
import urllib.request
import urllib.error
import urllib.parse

BASE = "http://127.0.0.1:8080/api"

# 分类 ID（由 seed_categories.sql 创建，稳定）
CAT = {
    "变量与类型": 23, "面向对象": 24, "异常与集合": 25,
    "自动配置": 26, "RESTful 接口": 27, "事务管理": 28,
    "SQL 查询": 29, "索引与优化": 30, "事务与锁": 31,
    "组件与路由": 32, "状态管理": 33, "ECharts 图表": 34,
}

# 题型：1单选 2多选 3判断 4简答；难度：1简单 2中等 3困难
QUESTIONS = [
    # ===== Java 基础 · 变量与类型 =====
    ("变量与类型", 1, 1, "Java 中，下列哪个关键字用于声明一个不可重新赋值的常量？",
     [{"key": "A", "text": "static"}, {"key": "B", "text": "final"},
      {"key": "C", "text": "const"}, {"key": "D", "text": "volatile"}], "B",
     "final 修饰的变量一旦赋值便不能再修改；const 是 Java 保留字但未被使用。", 5),
    ("变量与类型", 1, 1, "关于基本数据类型，下列说法正确的是？",
     [{"key": "A", "text": "int 占 2 字节"}, {"key": "B", "text": "boolean 占 1 字节"},
      {"key": "C", "text": "char 占 2 字节"}, {"key": "D", "text": "long 占 4 字节"}], "C",
     "Java 中 char 为 2 字节，int 为 4 字节，long 为 8 字节，boolean 大小未严格定义。", 5),
    ("变量与类型", 1, 2, "关于 Java 中的自动装箱与拆箱，下列说法正确的是？",
     [{"key": "A", "text": "int 可以自动转换为 Integer"},
      {"key": "B", "text": "Integer 与 int 不能用 == 比较"},
      {"key": "C", "text": "装箱不会带来任何性能开销"},
      {"key": "D", "text": "null 可以自动拆箱为 int"}], "A",
     "int 装箱为 Integer、Integer 拆箱为 int 均可自动完成；null 拆箱会抛 NPE，拆箱存在对象创建开销。", 5),

    # ===== Java 基础 · 面向对象 =====
    ("面向对象", 1, 2, "面向对象三大基本特性是？",
     [{"key": "A", "text": "封装、继承、多态"}, {"key": "B", "text": "抽象、继承、重载"},
      {"key": "C", "text": "封装、多态、重载"}, {"key": "D", "text": "继承、多态、反射"}], "A",
     "封装隐藏内部实现，继承实现代码复用，多态允许同一接口不同表现，是面向对象三大特性。", 5),
    ("面向对象", 1, 2, "关于接口和抽象类，下列说法错误的是？",
     [{"key": "A", "text": "接口中的方法默认是 public abstract"},
      {"key": "B", "text": "抽象类可以有非抽象方法"},
      {"key": "C", "text": "一个类可以实现多个接口"},
      {"key": "D", "text": "一个类可以继承多个抽象类"}], "D",
     "Java 是单继承，一个类只能继承一个抽象类，但可以实现多个接口。", 5),
    ("面向对象", 4, 3, "请简述 Java 中方法重载（Overload）与方法重写（Override）的区别。",
     [], "重载：同一类中方法名相同参数不同，编译期多态；重写：子类重新定义父类方法，方法签名相同，运行期多态，里氏替换原则",
     "重载发生在编译期，靠参数列表区分；重写发生在运行期，要求子类方法与父类签名一致、返回值兼容，且不能缩小访问权限。", 10),

    # ===== Java 基础 · 异常与集合 =====
    ("异常与集合", 1, 2, "关于 Java 异常体系，下列说法正确的是？",
     [{"key": "A", "text": "Error 和 Exception 都继承自 Throwable"},
      {"key": "B", "text": "RuntimeException 必须强制捕获"},
      {"key": "C", "text": "checked exception 必须声明或捕获"},
      {"key": "D", "text": "finally 块一定会执行"}], "A",
     "Throwable 是异常体系根类，子类为 Error 和 Exception；RuntimeException 是非受检异常，不强制捕获。", 5),
    ("异常与集合", 1, 2, "下列关于 ArrayList 和 LinkedList 的说法，正确的是？",
     [{"key": "A", "text": "ArrayList 基于数组，随机访问快"},
      {"key": "B", "text": "LinkedList 基于链表，插入删除快"},
      {"key": "C", "text": "ArrayList 插入元素一定比 LinkedList 慢"},
      {"key": "D", "text": "两者都是线程安全的"}], "A",
     "ArrayList 底层为动态数组，支持 O(1) 随机访问；LinkedList 为双向链表，首尾增删 O(1)；两者均非线程安全。", 5),
    ("异常与集合", 3, 1, "Java 的 HashMap 是线程安全的。",
     [], "错", "HashMap 非线程安全，并发场景应使用 ConcurrentHashMap 或 Collections.synchronizedMap。", 5),

    # ===== Spring Boot · 自动配置 =====
    ("自动配置", 1, 2, "Spring Boot 自动配置的核心机制是？",
     [{"key": "A", "text": "@SpringBootApplication 上的 @EnableAutoConfiguration"},
      {"key": "B", "text": "手动编写大量 XML 配置"},
      {"key": "C", "text": "通过 SPI 加载 spring.factories / AutoConfiguration.imports"},
      {"key": "D", "text": "依赖注入容器自动创建对象"}], "C",
     "Spring Boot 通过 SPI 机制加载 META-INF/spring/...AutoConfiguration.imports 中的配置类实现自动装配。", 5),
    ("自动配置", 1, 2, "@SpringBootApplication 注解不包含以下哪个注解？",
     [{"key": "A", "text": "@SpringBootConfiguration"},
      {"key": "B", "text": "@EnableAutoConfiguration"},
      {"key": "C", "text": "@ComponentScan"},
      {"key": "D", "text": "@Transactional"}], "D",
     "@SpringBootApplication 组合了 @SpringBootConfiguration、@EnableAutoConfiguration、@ComponentScan 三个注解，不含 @Transactional。", 5),

    # ===== Spring Boot · RESTful 接口 =====
    ("RESTful 接口", 1, 1, "按照 RESTful 规范，查询资源通常使用哪个 HTTP 方法？",
     [{"key": "A", "text": "POST"}, {"key": "B", "text": "GET"},
      {"key": "C", "text": "DELETE"}, {"key": "D", "text": "PATCH"}], "B",
     "GET 用于查询资源，POST 新建，PUT 整体更新，DELETE 删除，符合 REST 语义。", 5),
    ("RESTful 接口", 1, 2, "关于 @RestController 与 @Controller 的区别，正确的是？",
     [{"key": "A", "text": "@RestController 等于 @Controller + @ResponseBody"},
      {"key": "B", "text": "@Controller 返回 JSON 需加 @ResponseBody"},
      {"key": "C", "text": "两者完全等价"},
      {"key": "D", "text": "@RestController 只能返回字符串"}], "A",
     "@RestController 是 @Controller 和 @ResponseBody 的组合注解，返回对象直接序列化为 JSON。", 5),

    # ===== Spring Boot · 事务管理 =====
    ("事务管理", 1, 2, "Spring 中 @Transactional 默认的传播行为是？",
     [{"key": "A", "text": "REQUIRED"}, {"key": "B", "text": "REQUIRES_NEW"},
      {"key": "C", "text": "SUPPORTS"}, {"key": "D", "text": "NEVER"}], "A",
     "默认传播行为为 REQUIRED：存在事务则加入，不存在则新建。", 5),
    ("事务管理", 4, 3, "请说明 @Transactional 在什么情况下会失效。",
     [], "同类内部方法调用未经代理，非public方法，异常被catch未抛出，受检异常默认不回滚，类未被Spring容器管理",
     "事务基于 AOP 代理实现，只有通过代理对象调用且方法为 public 时才生效；异常被吞掉或为受检异常时默认不触发回滚。", 10),

    # ===== 数据库 · SQL 查询 =====
    ("SQL 查询", 1, 1, "SQL 中用于统计行数的聚合函数是？",
     [{"key": "A", "text": "SUM()"}, {"key": "B", "text": "AVG()"},
      {"key": "C", "text": "COUNT()"}, {"key": "D", "text": "MAX()"}], "C",
     "COUNT() 统计行数，SUM 求和，AVG 求平均，MAX 求最大值。", 5),
    ("SQL 查询", 1, 2, "关于 GROUP BY 和 HAVING，下列说法正确的是？",
     [{"key": "A", "text": "HAVING 用于过滤分组后的结果"},
      {"key": "B", "text": "WHERE 用于过滤分组前的行"},
      {"key": "C", "text": "HAVING 可以使用聚合函数"},
      {"key": "D", "text": "两者完全等价"}], "A",
     "WHERE 在分组前过滤行，HAVING 在分组后过滤组，HAVING 中可使用聚合函数。", 5),
    ("SQL 查询", 1, 2, "下列哪个 JOIN 会返回左表全部记录，即使右表无匹配？",
     [{"key": "A", "text": "INNER JOIN"}, {"key": "B", "text": "LEFT JOIN"},
      {"key": "C", "text": "RIGHT JOIN"}, {"key": "D", "text": "CROSS JOIN"}], "B",
     "LEFT JOIN 返回左表全部行，右表无匹配时补 NULL。", 5),

    # ===== 数据库 · 索引与优化 =====
    ("索引与优化", 1, 2, "MySQL InnoDB 默认使用的索引结构是？",
     [{"key": "A", "text": "哈希表"}, {"key": "B", "text": "B+ 树"},
      {"key": "C", "text": "红黑树"}, {"key": "D", "text": "跳表"}], "B",
     "InnoDB 使用 B+ 树作为索引结构，叶子节点存数据且有序链表连接，适合范围查询。", 5),
    ("索引与优化", 1, 2, "关于数据库索引，下列说法错误的是？",
     [{"key": "A", "text": "索引能提高查询速度"},
      {"key": "B", "text": "索引越多越好"},
      {"key": "C", "text": "索引会降低写入性能"},
      {"key": "D", "text": "联合索引遵循最左前缀原则"}], "B",
     "索引并非越多越好，过多索引会占用空间并拖慢增删改操作，需要权衡。", 5),

    # ===== 数据库 · 事务与锁 =====
    ("事务与锁", 1, 2, "事务的 ACID 特性中，I 代表？",
     [{"key": "A", "text": "原子性"}, {"key": "B", "text": "一致性"},
      {"key": "C", "text": "隔离性"}, {"key": "D", "text": "持久性"}], "C",
     "ACID：Atomicity 原子性、Consistency 一致性、Isolation 隔离性、Durability 持久性。", 5),
    ("事务与锁", 1, 2, "MySQL InnoDB 默认的事务隔离级别是？",
     [{"key": "A", "text": "读未提交"}, {"key": "B", "text": "读已提交"},
      {"key": "C", "text": "可重复读"}, {"key": "D", "text": "串行化"}], "C",
     "InnoDB 默认隔离级别为可重复读（REPEATABLE READ），通过 MVCC 和间隙锁解决幻读问题。", 5),

    # ===== 前端 Vue3 · 组件与路由 =====
    ("组件与路由", 1, 1, "Vue3 中组合式 API 的入口函数是？",
     [{"key": "A", "text": "data()"}, {"key": "B", "text": "setup()"},
      {"key": "C", "text": "created()"}, {"key": "D", "text": "mounted()"}], "B",
     "setup() 是组合式 API 的入口，在组件创建前执行，用于定义响应式状态和方法。", 5),
    ("组件与路由", 1, 2, "Vue Router 中用于定义路由守卫的是？",
     [{"key": "A", "text": "beforeEach"}, {"key": "B", "text": "mounted"},
      {"key": "C", "text": "watch"}, {"key": "D", "text": "computed"}], "A",
     "router.beforeEach 是全局前置守卫，常用于登录鉴权和权限控制。", 5),

    # ===== 前端 Vue3 · 状态管理 =====
    ("状态管理", 1, 1, "Pinia 中定义状态仓库使用的函数是？",
     [{"key": "A", "text": "createStore"}, {"key": "B", "text": "defineStore"},
      {"key": "C", "text": "useStore"}, {"key": "D", "text": "new Store"}], "B",
     "Pinia 使用 defineStore(id, options) 定义仓库，替代 Vuex 的 createStore。", 5),
    ("状态管理", 1, 2, "关于 Pinia 相比 Vuex 的优势，下列说法错误的是？",
     [{"key": "A", "text": "支持 TypeScript 类型推导"},
      {"key": "B", "text": "去掉了 mutations，直接修改 state"},
      {"key": "C", "text": "不支持模块化"},
      {"key": "D", "text": "更轻量简洁"}], "C",
     "Pinia 天然支持多仓库模块化，无需像 Vuex 那样嵌套 modules。", 5),

    # ===== 前端 Vue3 · ECharts 图表 =====
    ("ECharts 图表", 1, 2, "ECharts 初始化图表的正确方式是？",
     [{"key": "A", "text": "new Chart()"}, {"key": "B", "text": "echarts.init(dom)"},
      {"key": "C", "text": "echarts.create(dom)"}, {"key": "D", "text": "Chart.render()"}], "B",
     "ECharts 通过 echarts.init(dom) 在指定 DOM 元素上创建图表实例，再调用 setOption 配置。", 5),
    ("ECharts 图表", 4, 3, "在 Vue3 中使用 ECharts 绘制图表时，为什么要调用 resize()？",
     [], "容器尺寸变化时图表不自动重绘，需在resize事件中调用图表实例的resize方法重新计算尺寸，避免变形或留白",
     "ECharts 在初始化时按容器尺寸绘制，容器变化后不会感知，需手动监听 resize 事件并调用实例的 resize() 重新布局。", 10),
]


def call(method, path, body=None, params=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"code": e.code, "message": e.read().decode("utf-8")[:200]}


def main():
    # 幂等：先查已存在的真实题目标题（以固定前缀标记）
    existing = set()
    page = 1
    while True:
        r = call("GET", "/question/list", params={"keyword": "【真题】", "pageNum": page, "pageSize": 200})
        if r.get("code") != 200:
            print("查询失败:", r.get("message"))
            break
        recs = r["data"]["records"]
        for q in recs:
            existing.add(q["title"])
        if page >= r["data"]["pages"]:
            break
        page += 1
    print("已存在真实题:", len(existing))

    added = 0
    skipped = 0
    for cat_name, qtype, diff, title, options, answer, analysis, score in QUESTIONS:
        full_title = "【真题】" + title
        if full_title in existing:
            skipped += 1
            continue
        body = {
            "categoryId": CAT[cat_name], "title": full_title, "type": qtype,
            "difficulty": diff, "optionsJson": json.dumps(options, ensure_ascii=False),
            "answer": answer, "analysis": analysis, "score": score,
        }
        r = call("POST", "/question", body)
        if r.get("code") == 200:
            added += 1
        else:
            print("新增失败:", title, r.get("message"))
    print("新增真实题:", added, " 跳过(已存在):", skipped, " 总计题库:", len(QUESTIONS))


if __name__ == "__main__":
    main()
