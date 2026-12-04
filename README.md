# AI 链习室（智能刷题与在线考试系统）

计算机系统综合开发实训项目。基于尚硅谷《硅谷AI链习室》视频教程实现，业务覆盖智能刷题、在线考试、智能组卷、成绩查询、答题数据统计与 AI 自动判卷。

## 技术栈

- 后端：Java 17 + Spring Boot 3.x + MyBatis-Plus
- 数据库：MySQL 8；缓存：Redis；文件存储：MinIO
- 前端：Vue 3 + Element Plus + Vite
- 接口文档：Knife4j

## 分层约定

controller / service / mapper 三层分离，业务逻辑写在 service 层，不写在 controller 或 mapper 中。

## 代码仓库

https://github.com/Yishu-eng/ai-lianxishi

## 开发进度

- [x] 第 1 周：选题、需求与技术选型确定（详见过程记录册第一章）
- [x] 第 2 周：后端工程搭建与核心模块实现（轮播图缓存、三级分类树、题目分页筛选、试卷组卷与总分校验、考试与自动判卷；4 个测试脚本 32 用例全通过，详见过程记录册第二章）
- [ ] 第 3 周：功能测试与性能优化
- [ ] 第 4 周：部署与项目总结
