# -*- coding: utf-8 -*-
"""第七批题库扩充（幂等）：新增 20 道真题，补强薄弱题型难度格。
当前薄弱格：多选中等8、判断中等8、判断困难7、简答简单8、简答中等8，
本批按每格 +4 补充，覆盖 12 个二级知识点。标题含【真题】前缀，按标题幂等去重。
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

# (知识点, 题型, 难度, 题干, 选项, 答案, 解析, 分值)
# 题型 1单选 2多选 3判断 4简答；难度 1简单 2中等 3困难
QUESTIONS = [
    # ===== 判断困难（补 4）=====
    ("索引与优化", 3, 3, "【真题】MySQL InnoDB 中建立联合索引 (a,b) 后，仅以 WHERE b=1 为条件的查询可以利用该索引加速。", [], "错",
     "联合索引遵循最左前缀原则，跳过左列 a 直接用 b 无法命中联合索引，会退化为全表扫描或其他索引。", 5),
    ("事务与锁", 3, 3, "【真题】在 InnoDB 可重复读隔离级别下，普通 SELECT 快照读基于 MVCC，不会加行锁，也不会阻塞其他事务插入。", [], "对",
     "普通 SELECT 是一致性非锁定读，读取 undo 日志中的快照版本，不加锁，因此不阻塞其他事务的插入或修改。", 5),
    ("自动配置", 3, 3, "【真题】Spring Boot 的 @ConditionalOnMissingBean 表示当容器中不存在指定类型的 Bean 时才装配当前 Bean。", [], "对",
     "@ConditionalOnMissingBean 是条件装配注解，容器中没有对应 Bean 时才生效，常用于允许用户自定义 Bean 覆盖默认实现。", 5),
    ("状态管理", 3, 3, "【真题】Pinia 的 action 既可以是同步函数也可以是异步函数，而 Vuex 的 mutation 必须是同步函数。", [], "对",
     "Vuex 要求 mutation 同步以保证状态可追踪，异步逻辑放 action；Pinia 取消了 mutation，action 直接支持同步与异步。", 5),

    # ===== 判断中等（补 4）=====
    ("变量与类型", 3, 2, "【真题】Java 中 String 是不可变类，对字符串做拼接操作会生成新的字符串对象。", [], "对",
     "String 内部字符数组为 final 且不可变，拼接会创建新对象，频繁拼接应使用 StringBuilder。", 5),
    ("RESTful 接口", 3, 2, "【真题】HTTP 状态码 401 表示请求资源不存在，404 表示请求未授权。", [], "错",
     "401 表示未授权（未登录或凭证无效），404 表示资源不存在，两者含义被互换了。", 5),
    ("SQL 查询", 3, 2, "【真题】SQL 中 LEFT JOIN 会返回左表的全部记录，右表无匹配时对应列为 NULL。", [], "对",
     "左外连接以左表为基准，右表无匹配行的列以 NULL 填充，这是 LEFT JOIN 与 INNER JOIN 的核心区别。", 5),
    ("异常与集合", 3, 2, "【真题】Java 中受检异常（checked exception）必须显式捕获或声明抛出，运行时异常则没有这一强制要求。", [], "对",
     "受检异常在编译期强制处理，运行时异常（RuntimeException 及其子类）可不捕获也不声明，交由运行时处理。", 5),

    # ===== 多选中等（补 4）=====
    ("面向对象", 2, 2, "【真题】下列关于 Java 抽象类与接口的说法，正确的有？",
     [{"key":"A","text":"抽象类可以包含抽象方法"},{"key":"B","text":"接口可以包含 default 方法"},
      {"key":"C","text":"一个类可以实现多个接口"},{"key":"D","text":"一个类可以继承多个抽象类"}],
     "ABC", "类只能单继承，因此不能继承多个抽象类；接口支持 default 方法，类可实现多个接口。", 5),
    ("事务管理", 2, 2, "【真题】下列场景中，会导致 Spring @Transactional 事务失效的有？",
     [{"key":"A","text":"同类内部方法互相调用"},{"key":"B","text":"异常被 catch 后未继续抛出"},
      {"key":"C","text":"标注在 non-public 方法上"},{"key":"D","text":"方法抛出 RuntimeException"}],
     "ABC", "内部调用绕过代理、吞掉异常、非 public 方法都会使事务失效；抛 RuntimeException 默认会触发回滚，事务有效。", 5),
    ("组件与路由", 2, 2, "【真题】Vue 3 中可以实现组件间通信的方式有？",
     [{"key":"A","text":"props 父传子"},{"key":"B","text":"emit 子传父"},
      {"key":"C","text":"provide/inject 跨层级"},{"key":"D","text":"Pinia 状态共享"}],
     "ABCD", "四者都是 Vue 3 组件通信方式：props/emit 用于父子，provide/inject 跨层级，Pinia 做全局状态共享。", 5),
    ("SQL 查询", 2, 2, "【真题】下列关于 SQL 聚合函数的说法，正确的有？",
     [{"key":"A","text":"COUNT(*) 统计行数"},{"key":"B","text":"SUM 忽略 NULL 值"},
      {"key":"C","text":"AVG 忽略 NULL 值"},{"key":"D","text":"MAX 可用于字符类型"}],
     "ABCD", "COUNT(*) 统计所有行；SUM/AVG 计算时忽略 NULL；MAX/MIN 可用于数值、字符、日期等可比较类型。", 5),

    # ===== 简答简单（补 4）=====
    ("变量与类型", 4, 1, "【真题】简述 Java 中 == 与 equals 方法的区别。", [],
     "== 比较值或引用地址；equals 默认比较地址，可被重写为比较内容",
     "== 对基本类型比较数值，对引用类型比较对象地址；equals 是 Object 的方法，默认比较地址，String、Integer 等重写后比较内容是否相等。", 10),
    ("自动配置", 4, 1, "【真题】简述 Spring Boot 自动配置的基本原理。", [],
     "基于 classpath 与条件注解自动装配 Bean，通过 starter 与 @EnableAutoConfiguration 实现",
     "Spring Boot 启动时扫描 META-INF/spring.factories（或 AutoConfiguration.imports）中的自动配置类，依据 @Conditional 系列条件注解判断 classpath、Bean 是否存在，按需装配默认 Bean，starter 负责聚合依赖。", 10),
    ("RESTful 接口", 4, 1, "【真题】简述 HTTP 中 GET 与 POST 请求的主要区别。", [],
     "GET 用于获取资源、参数在 URL、可缓存；POST 用于提交数据、参数在请求体、通常不缓存",
     "GET 语义是获取资源，参数附在 URL 后，可被缓存和收藏，长度有限；POST 语义是提交或创建资源，数据放在请求体中，一般不缓存，适合传输较大或敏感数据。", 10),
    ("ECharts 图表", 4, 1, "【真题】简述在 Vue 3 项目中集成 ECharts 的基本步骤。", [],
     "安装 echarts、在组件中引入并初始化实例、设置 option、随容器变化 resize 并在卸载时 dispose",
     "先 npm 安装 echarts；在组件挂载后拿到 DOM 容器，用 echarts.init 初始化实例；构造 option（含 xAxis、yAxis、series 等）调用 setOption 渲染；监听容器尺寸变化调用 resize，组件卸载时调用 dispose 释放实例避免内存泄漏。", 10),

    # ===== 简答中等（补 4）=====
    ("索引与优化", 4, 2, "【真题】简述 B+ 树索引相比 B 树更适合作为数据库索引的原因。", [],
     "B+ 树非叶子结点只存键不存数据，扇出更大、树更矮；叶子结点链表相连便于范围查询",
     "B+ 树内部结点只存索引键不存数据行，单个结点可容纳更多键，扇出更大、树高更低，磁盘 I/O 更少；所有数据都在叶子结点且叶子结点间以链表相连，范围查询只需顺序遍历叶子层，效率高于 B 树。", 10),
    ("事务与锁", 4, 2, "【真题】简述 MySQL InnoDB 中共享锁与排他锁的区别。", [],
     "共享锁 S 允许多个事务读同一资源、阻塞写；排他锁 X 独占资源、阻塞其他读写",
     "共享锁（S 锁）允许多个事务同时持有以读取数据，但阻止其他事务加排他锁写入；排他锁（X 锁）独占数据，持有期间其他事务既不能加共享锁也不能加排他锁，用于写操作，保证更新互斥。", 10),
    ("状态管理", 4, 2, "【真题】简述 Pinia 相比 Vuex 的主要优势。", [],
     "去除 mutations、类型推断更友好、无需嵌套模块、更轻量且天然支持多 store",
     "Pinia 去掉了 Vuex 的 mutations 层，action 直接同步异步皆可；基于 TypeScript 提供更好的类型推导；没有 modules 嵌套概念，多个 store 平铺即可；API 更简洁、体积更小，与 Vue 3 组合式 API 结合更自然。", 10),
    ("异常与集合", 4, 2, "【真题】简述 HashMap 的工作原理及扩容机制。", [],
     "基于数组+链表/红黑树，按 key 哈希定位桶；负载因子超阈值时容量翻倍并重新散列",
     "HashMap 以 Node 数组为桶，put 时按 key 的 hash 与容量取模定位桶，哈希冲突以链表解决，链表长度超 8 且数组容量达 64 时转红黑树；默认负载因子 0.75，当元素数超过容量×负载因子时扩容为原来 2 倍，并重新计算每个元素位置（rehash）。", 10),
]


def request(path, data=None, token=None, method=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = token
    body = json.dumps(data, ensure_ascii=False).encode("utf-8") if data is not None else None
    r = urllib.request.Request(BASE + path, data=body, headers=headers,
                               method=method or ("POST" if data is not None else "GET"))
    with urllib.request.urlopen(r, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    token = request("/auth/login", {"username": "teacher", "password": "123456"})["data"]["token"]
    # 幂等：拉现有全部标题
    existing = set()
    page = 1
    while True:
        res = request(f"/question/list?pageNum={page}&pageSize=100", token=token)["data"]
        for rec in res.get("records") or []:
            existing.add(rec["title"])
        if page >= (res.get("pages") or 1):
            break
        page += 1
    print("现有题目标题数:", len(existing))

    added, skipped = 0, 0
    for cat_name, typ, diff, title, options, answer, analysis, score in QUESTIONS:
        if title in existing:
            skipped += 1
            continue
        payload = {
            "categoryId": CAT[cat_name],
            "title": title,
            "type": typ,
            "difficulty": diff,
            "optionsJson": json.dumps(options, ensure_ascii=False),
            "answer": answer,
            "analysis": analysis,
            "score": score,
        }
        try:
            request("/question", payload, token=token)
            existing.add(title)
            added += 1
        except urllib.error.HTTPError as e:
            print("  失败:", title[:24], e.code, e.read().decode()[:120])

    # 刷新统计缓存
    try:
        request("/stat/refresh", {}, token=token)
        refreshed = True
    except Exception as e:
        refreshed = False
        print("缓存刷新失败:", e)

    print(f"本批新增 {added} 道，跳过（已存在）{skipped} 道，缓存刷新={'成功' if refreshed else '失败'}")
    q = request("/question/list?pageNum=1&pageSize=1", token=token)["data"]
    print("导入后题库总量:", q.get("total"))


if __name__ == "__main__":
    main()
