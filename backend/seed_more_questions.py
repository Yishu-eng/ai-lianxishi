# -*- coding: utf-8 -*-
"""第二批真实题库导入脚本（幂等）：在首批28道基础上再补20道，覆盖更多难度与题型。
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
    # ===== Java 基础 =====
    ("变量与类型", 3, 1, "Java 中 int 是基本数据类型，Integer 是其对应的包装类。",
     [], "对", "int 是八种基本类型之一，Integer 是它在 java.lang 包中的包装类，二者之间可自动装箱拆箱。", 5),
    ("变量与类型", 1, 1, "下列哪个选项是 Java 中合法的字符串常量？",
     [{"key": "A", "text": "'hello'"}, {"key": "B", "text": "\"hello\""},
      {"key": "C", "text": "`hello`"}, {"key": "D", "text": "<hello>"}], "B",
     "Java 字符串常量必须用双引号包裹；单引号用于字符常量且只能有一个字符。", 5),
    ("面向对象", 1, 2, "关于 Java 中的 this 关键字，下列说法正确的是？",
     [{"key": "A", "text": "this 指向当前对象实例"},
      {"key": "B", "text": "this 可以在静态方法中直接使用"},
      {"key": "C", "text": "this() 可用于调用本类其他构造方法"},
      {"key": "D", "text": "this 只能在构造方法中使用"}], "A",
     "this 代表当前对象实例，可在实例方法和构造方法中使用；静态方法中没有 this，this() 必须是构造方法首行。", 5),
    ("面向对象", 4, 3, "请简述面向对象中多态的实现条件。",
     [], "继承或实现接口，子类重写父类方法，父类引用指向子类对象，运行时根据实际对象调用对应方法",
     "多态需要三个条件：有继承或实现关系、子类重写父类方法、父类引用指向子类对象。调用时在运行期根据实际对象类型决定执行哪个重写方法。", 10),
    ("异常与集合", 1, 2, "关于 try-catch-finally，下列说法正确的是？",
     [{"key": "A", "text": "finally 块一定会执行"},
      {"key": "B", "text": "catch 可以有多个，按从具体到宽泛排列"},
      {"key": "C", "text": "finally 中可以省略"},
      {"key": "D", "text": "try 块必须紧跟 catch"}], "B",
     "catch 可有多个，异常子类必须排在父类前面；finally 可省略，遇到 System.exit 等情况不会执行。", 5),
    ("异常与集合", 2, 3, "下列哪些属于 Java 集合框架中的接口？",
     [{"key": "A", "text": "List"}, {"key": "B", "text": "Set"},
      {"key": "C", "text": "Map"}, {"key": "D", "text": "ArrayList"}], "ABC",
     "List、Set、Map 是集合框架三大接口，ArrayList 是 List 接口的具体实现类，不是接口。", 5),

    # ===== Spring Boot =====
    ("自动配置", 1, 3, "Spring Boot 中同一配置项在多种配置文件同时存在时的默认优先级，最低的是？",
     [{"key": "A", "text": "application.properties"},
      {"key": "B", "text": "命令行参数"},
      {"key": "C", "text": "环境变量"},
      {"key": "D", "text": "application.yml"}], "A",
     "命令行参数优先级最高，其次是环境变量、系统属性，配置文件优先级较低；同名 properties 与 yml 同时存在时 properties 优先。", 5),
    ("自动配置", 3, 1, "Spring Boot 默认的配置文件可以放在 resources 目录下，命名为 application.yml。",
     [], "对", "Spring Boot 默认会加载 classpath 下的 application.properties 或 application.yml 作为主配置文件。", 5),
    ("RESTful 接口", 1, 1, "HTTP 状态码 404 表示的含义是？",
     [{"key": "A", "text": "请求成功"}, {"key": "B", "text": "服务器内部错误"},
      {"key": "C", "text": "请求的资源不存在"}, {"key": "D", "text": "未授权"}], "C",
     "404 Not Found 表示服务器找不到请求的资源；500 为服务器内部错误，401 为未授权，200 为成功。", 5),
    ("RESTful 接口", 1, 2, "在 Spring MVC 中，获取 URL 路径中参数应使用哪个注解？",
     [{"key": "A", "text": "@RequestParam"}, {"key": "B", "text": "@PathVariable"},
      {"key": "C", "text": "@RequestBody"}, {"key": "D", "text": "@RequestHeader"}], "B",
     "@PathVariable 取值 URL 路径占位符如 /user/{id}；@RequestParam 取查询参数，@RequestBody 取请求体。", 5),
    ("事务管理", 1, 3, "Spring 中 @Transactional 的 isolation 属性用于设置？",
     [{"key": "A", "text": "事务传播行为"}, {"key": "B", "text": "事务隔离级别"},
      {"key": "C", "text": "事务超时时间"}, {"key": "D", "text": "是否只读"}], "B",
     "isolation 设置事务隔离级别，propagation 设置传播行为，timeout 设置超时，readOnly 设置只读。", 5),
    ("事务管理", 3, 2, "@Transactional 注解可以直接生效在 private 修饰的方法上。",
     [], "错", "事务基于 AOP 代理，只对 public 方法生效；private 方法上的 @Transactional 会被忽略。", 5),

    # ===== 数据库 =====
    ("SQL 查询", 1, 1, "SQL 中用于去除重复记录的关键字是？",
     [{"key": "A", "text": "UNIQUE"}, {"key": "B", "text": "DISTINCT"},
      {"key": "C", "text": "DIFFERENT"}, {"key": "D", "text": "GROUP"}], "B",
     "SELECT DISTINCT Column FROM Table 用于过滤重复行；UNIQUE 是建表时的约束关键字。", 5),
    ("SQL 查询", 4, 3, "请说明 INNER JOIN 与 LEFT JOIN 的区别。",
     [], "内连接只返回两表都匹配的记录，左连接返回左表全部记录右表无匹配补NULL",
     "INNER JOIN 只返回两表中满足连接条件的交集记录；LEFT JOIN 返回左表全部记录，右表无匹配时对应字段补 NULL。", 10),
    ("索引与优化", 1, 2, "联合索引 (a, b, c) 在 InnoDB 中，下列哪个查询条件无法利用该索引？",
     [{"key": "A", "text": "WHERE a = 1"},
      {"key": "B", "text": "WHERE a = 1 AND b = 2"},
      {"key": "C", "text": "WHERE b = 2"},
      {"key": "D", "text": "WHERE a = 1 AND c = 3"}], "C",
     "联合索引遵循最左前缀原则，缺少最左列 a 时无法使用该索引；含 a 的条件可部分利用索引。", 5),
    ("索引与优化", 3, 1, "数据库中的索引建得越多，查询和写入性能都会越来越好。",
     [], "错", "索引过多会占用额外存储并降低写入性能（每次增删改都要维护索引），需要按需建立。", 5),
    ("事务与锁", 1, 2, "事务 ACID 特性中，D 代表的是？",
     [{"key": "A", "text": "原子性"}, {"key": "B", "text": "一致性"},
      {"key": "C", "text": "隔离性"}, {"key": "D", "text": "持久性"}], "D",
     "Durability 持久性指事务提交后对数据的改变是永久的，即使系统故障也不丢失。", 5),
    ("事务与锁", 1, 3, "一个事务在读取过程中，另一个事务提交了新数据导致前后两次读取结果不一致，这种现象称为？",
     [{"key": "A", "text": "脏读"}, {"key": "B", "text": "不可重复读"},
      {"key": "C", "text": "幻读"}, {"key": "D", "text": "丢失更新"}], "B",
     "不可重复读指同一事务内两次读取同一行数据不一致（被其他事务UPDATE提交）；幻读指读到其他事务新增的行。", 5),

    # ===== 前端 Vue3 =====
    ("组件与路由", 1, 2, "Vue3 中 ref 与 reactive 的主要区别是？",
     [{"key": "A", "text": "ref 只能定义基本类型，reactive 只能定义对象"},
      {"key": "B", "text": "ref 通过 .value 访问，reactive 直接访问属性"},
      {"key": "C", "text": "两者完全等价"},
      {"key": "D", "text": "reactive 不支持嵌套对象"}], "B",
     "ref 可包裹任意类型，模板中自动解包但脚本中需用 .value；reactive 只接受对象，直接访问属性。", 5),
    ("组件与路由", 2, 3, "下列哪些属于 Vue3 组合式 API 的生命周期钩子？",
     [{"key": "A", "text": "onMounted"}, {"key": "B", "text": "onUnmounted"},
      {"key": "C", "text": "onUpdated"}, {"key": "D", "text": "created"}], "ABC",
     "onMounted、onUnmounted、onUpdated 是组合式 API 钩子；created 是选项式 API 钩子，组合式 API 中直接在 setup 中编写初始化逻辑。", 5),
    ("状态管理", 1, 1, "Pinia 的 defineStore 中，用于定义派生状态的是？",
     [{"key": "A", "text": "state"}, {"key": "B", "text": "getters"},
      {"key": "C", "text": "actions"}, {"key": "D", "text": "mutations"}], "B",
     "getters 相当于计算属性，用于派生状态；state 存状态，actions 存修改方法，Pinia 没有 mutations。", 5),
    ("ECharts 图表", 1, 2, "ECharts 中向图表传入配置项数据的方法是？",
     [{"key": "A", "text": "setOption"}, {"key": "B", "text": "setData"},
      {"key": "C", "text": "render"}, {"key": "D", "text": "update"}], "A",
     "通过 chartInstance.setOption(option) 设置或更新图表配置与数据，支持合并更新。", 5),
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
    print("已存在真题:", len(existing))

    added = skipped = 0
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
    print("新增真题:", added, " 跳过(已存在):", skipped, " 本批总计:", len(QUESTIONS))


if __name__ == "__main__":
    main()
