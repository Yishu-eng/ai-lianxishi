-- 前端演示数据：知识点分类 + 演示题归类（幂等，可重复执行）
-- 执行：mysql -h 127.0.0.1 -P 3307 -u root ai_lianxishi < seed_categories.sql
USE ai_lianxishi;

-- 1. 先把老的测试分类逻辑删除（名字是 level1-root 之类），不影响其它数据
UPDATE question_category SET is_deleted = 1 WHERE name IN ('level1-root','level2-child','level3-grandchild');

-- 2. 造 4 个一级知识点分类（不存在才插）
INSERT INTO question_category (parent_id, name, sort_order) SELECT 0,'Java 基础',1 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='Java 基础' AND is_deleted=0);
INSERT INTO question_category (parent_id, name, sort_order) SELECT 0,'Spring Boot',2 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='Spring Boot' AND is_deleted=0);
INSERT INTO question_category (parent_id, name, sort_order) SELECT 0,'数据库',3 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='数据库' AND is_deleted=0);
INSERT INTO question_category (parent_id, name, sort_order) SELECT 0,'前端 Vue3',4 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='前端 Vue3' AND is_deleted=0);

-- 3. 造二级分类（不存在才插）
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='Java 基础' AND is_deleted=0),'变量与类型',1 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='变量与类型' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='Java 基础' AND is_deleted=0),'面向对象',2 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='面向对象' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='Java 基础' AND is_deleted=0),'异常与集合',3 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='异常与集合' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='Spring Boot' AND is_deleted=0),'自动配置',1 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='自动配置' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='Spring Boot' AND is_deleted=0),'RESTful 接口',2 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='RESTful 接口' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='Spring Boot' AND is_deleted=0),'事务管理',3 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='事务管理' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='数据库' AND is_deleted=0),'SQL 查询',1 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='SQL 查询' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='数据库' AND is_deleted=0),'索引与优化',2 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='索引与优化' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='数据库' AND is_deleted=0),'事务与锁',3 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='事务与锁' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='前端 Vue3' AND is_deleted=0),'组件与路由',1 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='组件与路由' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='前端 Vue3' AND is_deleted=0),'状态管理',2 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='状态管理' AND is_deleted=0);
INSERT INTO question_category (parent_id,name,sort_order) SELECT (SELECT id FROM question_category WHERE name='前端 Vue3' AND is_deleted=0),'ECharts 图表',3 WHERE NOT EXISTS(SELECT 1 FROM question_category WHERE name='ECharts 图表' AND is_deleted=0);

-- 4. 把 15 道演示题轮流分配到 12 个子分类（用 mysql 变量模拟行号取模）
SET @n = 0;
UPDATE question q
JOIN (
    SELECT id, (@n := @n + 1) AS rn
    FROM question_category
    WHERE parent_id <> 0 AND is_deleted = 0
    ORDER BY id
) c ON c.rn = ((q.id - 354) MOD 12) + 1
SET q.category_id = c.id
WHERE q.title LIKE '演示题-%' AND q.is_deleted = 0;

-- 5. 验证
SELECT '=== 知识点分类 ===' AS info;
SELECT id,parent_id,name FROM question_category WHERE is_deleted=0 ORDER BY parent_id,id;
SELECT '=== 题目归属 ===' AS info;
SELECT q.id,c.name AS knowledge,q.title FROM question q LEFT JOIN question_category c ON q.category_id=c.id WHERE q.is_deleted=0 ORDER BY q.id LIMIT 15;
