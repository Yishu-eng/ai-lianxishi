# -*- coding: utf-8 -*-
"""第三批题库扩充（幂等）：新增 33 道真实练习题，覆盖 12 个知识点、4 种题型、3 档难度。
运行前确保后端 8080 已启动；导入后自动用老师账号刷新统计缓存。
"""
import json
import urllib.request
import urllib.error
import urllib.parse

BASE = "http://127.0.0.1:8080/api"

CAT = {
    "变量与类型": 23, "面向对象": 24, "异常与集合": 25,
    "自动配置": 26, "RESTful 接口": 27, "事务管理": 28,
    "SQL 查询": 29, "索引与优化": 30, "事务与锁": 31,
    "组件与路由": 32, "状态管理": 33, "ECharts 图表": 34,
}

# 题型 1单选 2多选 3判断 4简答；难度 1简单 2中等 3困难
QUESTIONS = [
    ("变量与类型", 1, 1, "Java 中下列哪个字面量是 long 类型？",
     [{"key":"A","text":"123"},{"key":"B","text":"123L"},{"key":"C","text":"1.23"},{"key":"D","text":"'a'"}],
     "B", "整数字面量默认为 int，后缀 L 或 l 表示 long 类型。", 5),
    ("变量与类型", 2, 2, "下列属于 Java 基本数据类型的有？",
     [{"key":"A","text":"int"},{"key":"B","text":"char"},{"key":"C","text":"boolean"},{"key":"D","text":"String"}],
     "ABC", "Java 八种基本类型：byte/short/int/long/float/double/char/boolean；String 是引用类型。", 5),
    ("变量与类型", 3, 1, "Java 中 char 类型占用 2 个字节。", [], "对",
     "Java char 采用 Unicode 编码，固定占 2 字节（16 位）。", 5),
    ("面向对象", 1, 2, "关于 Java 抽象类，下列说法正确的是？",
     [{"key":"A","text":"抽象类不能直接实例化"},{"key":"B","text":"抽象类必须包含抽象方法"},
      {"key":"C","text":"抽象类不能被子类继承"},{"key":"D","text":"抽象类不能有构造方法"}],
     "A", "抽象类不能直接 new；可以没有抽象方法；可以被继承；可以有构造器供子类调用。", 5),
    ("面向对象", 2, 3, "Java 8 及以后，接口中允许定义哪些成员？",
     [{"key":"A","text":"default 默认方法"},{"key":"B","text":"static 静态方法"},
      {"key":"C","text":"private 私有方法"},{"key":"D","text":"非 final 的实例变量"}],
     "ABC", "Java 8 支持 default/static 方法，Java 9 起支持 private 方法；接口变量默认 public static final。", 5),
    ("面向对象", 4, 3, "请简述面向对象中封装的意义。", [],
     "隐藏对象内部实现细节，只暴露公开接口；降低耦合、提高安全性和可维护性",
     "封装把数据和行为绑定在一起，通过访问修饰符隐藏内部细节，仅对外提供受控接口；好处是降低耦合、防止外部随意修改内部状态、便于后期维护和扩展。", 10),
    ("异常与集合", 1, 2, "ArrayList 的底层数据结构是？",
     [{"key":"A","text":"链表"},{"key":"B","text":"数组"},{"key":"C","text":"哈希表"},{"key":"D","text":"红黑树"}],
     "B", "ArrayList 底层是可动态扩容的 Object 数组，随机访问快，插入删除中间元素较慢。", 5),
    ("异常与集合", 3, 1, "HashMap 允许 null 键和 null 值。", [], "对",
     "HashMap 允许一个 null 键和多个 null 值；Hashtable 则不允许 null 键或 null 值。", 5),
    ("异常与集合", 2, 3, "下列属于线程安全的集合类有？",
     [{"key":"A","text":"Vector"},{"key":"B","text":"Hashtable"},
      {"key":"C","text":"ConcurrentHashMap"},{"key":"D","text":"ArrayList"}],
     "ABC", "Vector/Hashtable 方法用 synchronized 修饰，ConcurrentHashMap 使用分段/CAS 保证并发安全；ArrayList 非线程安全。", 5),
    ("自动配置", 1, 2, "下列哪个注解不是 @SpringBootApplication 组合的注解？",
     [{"key":"A","text":"@SpringBootConfiguration"},{"key":"B","text":"@EnableAutoConfiguration"},
      {"key":"C","text":"@ComponentScan"},{"key":"D","text":"@Controller"}],
     "D", "@SpringBootApplication 组合了 @SpringBootConfiguration、@EnableAutoConfiguration 和 @ComponentScan。", 5),
    ("自动配置", 3, 1, "Spring Boot 可以通过 application.yml 中的 server.port 修改服务端口。", [], "对",
     "server.port 是 Spring Boot Web 应用的常用配置项，用于指定内嵌 Tomcat 监听端口。", 5),
    ("自动配置", 4, 3, "请简述 Spring Boot 自动配置的基本原理。", [],
     "通过 @EnableAutoConfiguration 读取 META-INF/spring.factories 或 AutoConfiguration.imports，按条件注解装配 Bean",
     "Spring Boot 启动时会从类路径下的 spring.factories / AutoConfiguration.imports 读取自动配置类，再依据 @Conditional 系列条件注解判断类是否存在、Bean 是否缺失等，满足条件才把对应 Bean 注入容器。", 10),
    ("RESTful 接口", 1, 1, "在 GET /users/1 中，1 通常通过哪个注解接收？",
     [{"key":"A","text":"@RequestParam"},{"key":"B","text":"@PathVariable"},
      {"key":"C","text":"@RequestBody"},{"key":"D","text":"@CookieValue"}],
     "B", "URL 路径占位符 {id} 用 @PathVariable 接收；查询参数才用 @RequestParam。", 5),
    ("RESTful 接口", 2, 2, "RESTful API 中常用的 HTTP 方法包括？",
     [{"key":"A","text":"GET"},{"key":"B","text":"POST"},{"key":"C","text":"PUT"},{"key":"D","text":"DELETE"}],
     "ABCD", "GET 查询、POST 新增、PUT 整体更新、DELETE 删除，是 REST 风格最常用的四个方法。", 5),
    ("RESTful 接口", 3, 2, "POST 请求天然是幂等的。", [], "错",
     "幂等指多次执行效果相同；GET/PUT/DELETE 通常幂等，POST 用于新增资源，多次提交可能产生多条记录，不保证幂等。", 5),
    ("事务管理", 1, 2, "Spring 中 @Transactional 默认回滚的异常类型是？",
     [{"key":"A","text":"所有 Exception"},{"key":"B","text":"RuntimeException 及其子类"},
      {"key":"C","text":"Error"},{"key":"D","text":"CheckedException"}],
     "B", "默认只对 RuntimeException 和 Error 回滚；受检异常默认不回滚，可用 rollbackFor 指定。", 5),
    ("事务管理", 2, 3, "下列属于 SQL 标准事务隔离级别的有？",
     [{"key":"A","text":"READ UNCOMMITTED"},{"key":"B","text":"READ COMMITTED"},
      {"key":"C","text":"REPEATABLE READ"},{"key":"D","text":"SERIALIZABLE"}],
     "ABCD", "SQL 标准定义四个隔离级别，隔离性由低到高，并发性能通常随之降低。", 5),
    ("事务管理", 3, 1, "@Transactional 注解可以标注在类上，对该类所有 public 方法生效。", [], "对",
     "标注在类上时相当于给类中每个 public 方法加事务配置；方法上的注解优先级更高。", 5),
    ("SQL 查询", 1, 1, "SQL 中用于统计行数的聚合函数是？",
     [{"key":"A","text":"SUM"},{"key":"B","text":"COUNT"},{"key":"C","text":"AVG"},{"key":"D","text":"MAX"}],
     "B", "COUNT(*) 统计行数，SUM 求和，AVG 求平均，MAX 求最大值。", 5),
    ("SQL 查询", 1, 2, "关于 HAVING 与 WHERE，下列说法正确的是？",
     [{"key":"A","text":"WHERE 在分组前过滤行"},{"key":"B","text":"HAVING 在分组后过滤组"},
      {"key":"C","text":"HAVING 中可以使用聚合函数"},{"key":"D","text":"二者完全等价"}],
     "ABC", "WHERE 先过滤记录再 GROUP BY，HAVING 对分组结果过滤且可使用 COUNT/SUM 等聚合函数。", 5),
    ("SQL 查询", 4, 3, "请说明 GROUP BY 的典型使用场景。", [],
     "按某些字段把记录分组，并对每组使用聚合函数做统计，如按分类统计题目数",
     "GROUP BY 用于把相同值的行归为一组，常与 COUNT/SUM/AVG/MAX/MIN 搭配做分组统计，例如按 question_category 统计每个知识点的题目数量。", 10),
    ("索引与优化", 1, 2, "InnoDB 的 B+Tree 索引相比 B-Tree 更适合数据库查询，主要原因是？",
     [{"key":"A","text":"B+Tree 非叶子节点不存数据，扇出更大"},{"key":"B","text":"B+Tree 叶子节点有序相连便于范围查询"},
      {"key":"C","text":"B+Tree 不需要磁盘 IO"},{"key":"D","text":"B+Tree 只能用于唯一索引"}],
     "B", "B+Tree 所有数据都在叶子节点且叶子间有链表，范围扫描只需顺序遍历；非叶子节点不存数据也提升了扇出。", 5),
    ("索引与优化", 3, 1, "覆盖索引可以避免回表查询。", [], "对",
     "当查询列都包含在索引中时，引擎直接从索引返回数据，无需再根据主键回表读取整行。", 5),
    ("索引与优化", 2, 3, "下列哪些情况可能导致索引失效？",
     [{"key":"A","text":"对索引列使用函数"},{"key":"B","text":"字符串与数字隐式类型转换"},
      {"key":"C","text":"LIKE 以 % 开头"},{"key":"D","text":"使用等值查询"}],
     "ABC", "对列加函数、隐式转换、前置通配 LIKE 都可能导致优化器放弃索引；等值查询通常可以有效利用索引。", 5),
    ("事务与锁", 3, 1, "InnoDB 的行级锁是基于索引实现的。", [], "对",
     "InnoDB 行锁通过索引项加锁实现，如果查询没有命中索引可能退化为表锁。", 5),
    ("事务与锁", 1, 2, "执行 SELECT ... FOR UPDATE 时，InnoDB 会加什么锁？",
     [{"key":"A","text":"共享锁 S"},{"key":"B","text":"排他锁 X"},
      {"key":"C","text":"意向共享锁"},{"key":"D","text":"不加锁"}],
     "B", "SELECT ... FOR UPDATE 会对命中行加排他锁，其他事务不能修改或再加排他锁。", 5),
    ("事务与锁", 4, 3, "请简述脏读、不可重复读与幻读的区别。", [],
     "脏读读到未提交数据；不可重复读是同一事务两次读同一行结果不同；幻读是两次查询行数不同",
     "脏读：读到其他事务尚未提交的数据；不可重复读：同一事务内两次读同一行，因其他事务 UPDATE 提交而结果不同；幻读：同一事务内两次范围查询，因其他事务 INSERT 提交而行数不同。", 10),
    ("组件与路由", 1, 1, "Vue 3 中用于创建响应式对象的函数是？",
     [{"key":"A","text":"ref"},{"key":"B","text":"reactive"},{"key":"C","text":"computed"},{"key":"D","text":"watch"}],
     "B", "reactive 用于创建响应式对象；ref 可包裹任意值，脚本中通过 .value 访问。", 5),
    ("组件与路由", 3, 2, "vue-router 的 history 模式部署时通常需要服务器配置 fallback。", [], "对",
     "history 模式路径没有 #，直接访问子路径时服务端需返回 index.html，否则会 404。", 5),
    ("状态管理", 1, 1, "Pinia 中修改 state 的推荐方式是？",
     [{"key":"A","text":"在 actions 中定义方法修改"},{"key":"B","text":"组件中直接改任意属性"},
      {"key":"C","text":"使用 mutations"},{"key":"D","text":"只能替换整个 state"}],
     "A", "Pinia 没有 mutations，推荐在 actions 中封装修改逻辑，便于追踪与复用。", 5),
    ("状态管理", 2, 2, "Pinia 的 defineStore 中可以定义哪些内容？",
     [{"key":"A","text":"state"},{"key":"B","text":"getters"},{"key":"C","text":"actions"},{"key":"D","text":"mutations"}],
     "ABC", "Pinia store 由 state、getters、actions 三部分组成，不含 Vuex 的 mutations。", 5),
    ("ECharts 图表", 1, 1, "ECharts 中创建图表实例的方法是？",
     [{"key":"A","text":"echarts.init"},{"key":"B","text":"echarts.create"},
      {"key":"C","text":"new ECharts"},{"key":"D","text":"echarts.render"}],
     "A", "通过 echarts.init(dom) 创建实例，再调用 setOption 设置配置。", 5),
    ("ECharts 图表", 3, 2, "多次调用 setOption 时，新配置会完全替换旧配置。", [], "错",
     "setOption 默认是合并更新；如需完全替换，可传入第二个参数 notMerge=true。", 5),
]


def call(method, path, body=None, params=None, token=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body else None
    headers = {"Content-Type": "application/json; charset=utf-8"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"code": e.code, "message": e.read().decode("utf-8")[:300]}


def main():
    existing = set()
    page = 1
    while True:
        r = call("GET", "/question/list", params={"keyword": "【真题】", "pageNum": page, "pageSize": 200})
        if r.get("code") != 200:
            print("查询失败:", r.get("message"))
            return
        for q in r["data"]["records"]:
            existing.add(q["title"])
        if page >= r["data"]["pages"]:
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
    print(f"新增: {added}  跳过: {skipped}  失败: {failed}  本批共: {len(QUESTIONS)}")

    login = call("POST", "/auth/login", {"username": "teacher", "password": "123456"})
    if login.get("code") == 200:
        r = call("POST", "/stat/refresh", token=login["data"]["token"])
        print("统计缓存刷新:", r.get("code"), r.get("data"))


if __name__ == "__main__":
    main()
