-- AI 链习室 数据库初始化脚本
-- 对应视频 P4 数据库设计 + 任务书必做功能
-- 执行方式：mysql -h 127.0.0.1 -P 3307 -u root < schema.sql

CREATE DATABASE IF NOT EXISTS ai_lianxishi DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ai_lianxishi;

-- 1. 轮播图表
CREATE TABLE IF NOT EXISTS banner (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    title VARCHAR(100) NOT NULL DEFAULT '' COMMENT '标题',
    image_url VARCHAR(500) NOT NULL DEFAULT '' COMMENT '图片地址(MinIO)',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '状态 0-激活 1-禁用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='轮播图表';

-- 2. 题目分类表（支持树状结构）
CREATE TABLE IF NOT EXISTS question_category (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    parent_id BIGINT NOT NULL DEFAULT 0 COMMENT '父分类ID，0为顶级',
    name VARCHAR(100) NOT NULL COMMENT '分类名称',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='题目分类表';

-- 3. 题目表
CREATE TABLE IF NOT EXISTS question (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    category_id BIGINT NOT NULL COMMENT '分类ID',
    title VARCHAR(1000) NOT NULL COMMENT '题干',
    type TINYINT NOT NULL COMMENT '题型 1-单选 2-多选 3-判断 4-简答',
    difficulty TINYINT NOT NULL DEFAULT 1 COMMENT '难度 1-简单 2-中等 3-困难',
    options_json TEXT COMMENT '选项JSON数组（客观题）',
    answer TEXT NOT NULL COMMENT '标准答案',
    analysis TEXT COMMENT '解析',
    score INT NOT NULL DEFAULT 5 COMMENT '分值',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除',
    INDEX idx_category (category_id),
    INDEX idx_type_difficulty (type, difficulty)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='题目表';

-- 4. 试卷表
CREATE TABLE IF NOT EXISTS paper (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    name VARCHAR(200) NOT NULL COMMENT '试卷名称',
    total_score INT NOT NULL DEFAULT 100 COMMENT '总分',
    question_count INT NOT NULL DEFAULT 0 COMMENT '题目数量',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '状态 0-草稿 1-发布',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='试卷表';

-- 5. 试卷-题目关联表
CREATE TABLE IF NOT EXISTS paper_question (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    paper_id BIGINT NOT NULL COMMENT '试卷ID',
    question_id BIGINT NOT NULL COMMENT '题目ID',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '题号顺序',
    score INT NOT NULL DEFAULT 5 COMMENT '该题分值',
    INDEX idx_paper (paper_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='试卷题目关联表';

-- 6. 考试记录表
CREATE TABLE IF NOT EXISTS exam_record (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    paper_id BIGINT NOT NULL COMMENT '试卷ID',
    exam_name VARCHAR(200) NOT NULL COMMENT '考试名称',
    student_name VARCHAR(100) NOT NULL COMMENT '考生姓名（测试数据用虚构姓名）',
    start_time DATETIME NOT NULL COMMENT '开始时间',
    submit_time DATETIME COMMENT '提交时间',
    duration_minutes INT NOT NULL DEFAULT 60 COMMENT '限时（分钟）',
    total_score INT NOT NULL DEFAULT 100 COMMENT '总分',
    objective_score INT DEFAULT 0 COMMENT '客观题得分',
    subjective_score INT DEFAULT 0 COMMENT '主观题得分',
    ai_comment TEXT COMMENT 'AI 点评',
    status TINYINT NOT NULL DEFAULT 0 COMMENT '状态 0-进行中 1-已提交',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_paper (paper_id),
    INDEX idx_student (student_name),
    INDEX idx_status_submit (status, submit_time),
    INDEX idx_student_status (student_name, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='考试记录表';

-- 7. 答题明细表
CREATE TABLE IF NOT EXISTS exam_answer (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    record_id BIGINT NOT NULL COMMENT '考试记录ID',
    question_id BIGINT NOT NULL COMMENT '题目ID',
    student_answer TEXT COMMENT '考生答案',
    correct_answer TEXT COMMENT '标准答案',
    is_correct TINYINT DEFAULT 0 COMMENT '是否正确 1-是',
    score INT DEFAULT 0 COMMENT '得分',
    ai_comment TEXT COMMENT 'AI 点评（主观题）',
    INDEX idx_record (record_id),
    INDEX idx_question (question_id),
    INDEX idx_correct (is_correct)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='答题明细表';

-- 8. 管理员表
CREATE TABLE IF NOT EXISTS admin_user (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password_hash VARCHAR(200) NOT NULL COMMENT '密码哈希（不存明文）',
    role VARCHAR(20) NOT NULL DEFAULT 'admin' COMMENT '角色',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='管理员表';

-- 9. 系统用户表（学生端/老师端权限，SHA-256 密码哈希）
CREATE TABLE IF NOT EXISTS sys_user (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '登录账号',
    password_hash VARCHAR(100) NOT NULL COMMENT '密码哈希 SHA-256(username:password)',
    real_name VARCHAR(50) NOT NULL COMMENT '真实姓名',
    role VARCHAR(20) NOT NULL DEFAULT 'student' COMMENT '角色 student-学生 teacher-老师',
    student_no VARCHAR(50) COMMENT '学号',
    class_name VARCHAR(100) COMMENT '班级',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '1-启用 0-禁用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    is_deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除',
    INDEX idx_real_name (real_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统用户表';

-- 演示账号：密码明文均为 123456，哈希=SHA256(username:123456)
-- teacher/123456, student/123456
