package com.ai.lianxishi.mapper;

import com.ai.lianxishi.common.HotQuestion;
import com.ai.lianxishi.common.MasteryItem;
import com.ai.lianxishi.common.StatItem;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;
import java.util.Map;

/**
 * 统计专用 Mapper：全部只读聚合 SQL。
 * 知识点 = 叶子分类 question_category.name（题目按 category_id 归属）。
 */
@Mapper
public interface StatMapper {

    /** 知识点题目分布：只统计叶子知识点，避免根节点 0 值干扰图表 */
    @Select("SELECT c.name AS name, COUNT(q.id) AS value " +
            "FROM question_category c LEFT JOIN question q ON q.category_id = c.id AND q.is_deleted = 0 " +
            "WHERE c.is_deleted = 0 AND c.parent_id <> 0 " +
            "GROUP BY c.id, c.name ORDER BY value DESC")
    List<StatItem> knowledgeDistribution();

    /** 错题分布：按叶子知识点统计答错次数，过滤已删除题目与空分类 */
    @Select("SELECT COALESCE(c.name, '未分类') AS name, COUNT(*) AS value " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id AND q.is_deleted = 0 " +
            "LEFT JOIN question_category c ON q.category_id = c.id AND c.is_deleted = 0 " +
            "WHERE ea.is_correct = 0 OR ea.is_correct IS NULL " +
            "GROUP BY c.id, c.name ORDER BY value DESC")
    List<StatItem> wrongDistribution();

    /** 知识点掌握度：作答次数/答对次数/答错次数/掌握度/最近作答时间 */
    @Select("SELECT COALESCE(c.name, '未分类') AS knowledge, COUNT(*) AS total, " +
            "SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) AS correct, " +
            "SUM(CASE WHEN ea.is_correct = 0 OR ea.is_correct IS NULL THEN 1 ELSE 0 END) AS wrong, " +
            "ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) AS mastery, " +
            "DATE_FORMAT(MAX(er.submit_time), '%Y-%m-%d %H:%i') AS lastTime " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id AND q.is_deleted = 0 " +
            "JOIN exam_record er ON er.id = ea.record_id AND er.status IN (1,2) " +
            "LEFT JOIN question_category c ON q.category_id = c.id AND c.is_deleted = 0 " +
            "GROUP BY c.id, c.name ORDER BY mastery ASC")
    List<MasteryItem> knowledgeMastery();

    /** 热门题目：作答次数优先、正确率低者优先，并给出推荐理由 */
    @Select("SELECT q.id AS questionId, q.title AS title, COALESCE(c.name, '未分类') AS knowledge, " +
            "q.type AS type, q.difficulty AS difficulty, " +
            "COUNT(ea.id) AS answerCount, " +
            "SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) AS correctCount, " +
            "ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(ea.id)) AS correctRate, " +
            "CASE WHEN ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(ea.id)) < 60 " +
            "THEN '高频易错，优先巩固' ELSE '高频作答，重点掌握' END AS reason " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id AND q.is_deleted = 0 " +
            "LEFT JOIN question_category c ON q.category_id = c.id AND c.is_deleted = 0 " +
            "GROUP BY q.id, q.title, c.name, q.type, q.difficulty " +
            "ORDER BY answerCount DESC, correctRate ASC LIMIT #{limit}")
    List<HotQuestion> hotQuestions(Integer limit);

    /** 考试排行榜：支持 all/week/month，按平均分、最高分、参考次数多级排序 */
    @Select({"<script>",
            "SELECT r.student_name AS name, u.class_name AS className, ",
            "COUNT(*) AS value, SUM(r.total_score) AS totalScore, ",
            "ROUND(AVG(r.total_score)) AS avgScore, MAX(r.total_score) AS maxScore, ",
            "ROUND(SUM(CASE WHEN r.total_score >= 60 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) AS passRate ",
            "FROM exam_record r ",
            "LEFT JOIN sys_user u ON u.real_name = r.student_name AND u.is_deleted = 0 AND u.role = 'student' ",
            "WHERE r.status IN (1,2) ",
            "<if test=\"period == 'week'\">AND r.submit_time >= DATE_SUB(NOW(), INTERVAL 7 DAY) </if>",
            "<if test=\"period == 'month'\">AND r.submit_time >= DATE_SUB(NOW(), INTERVAL 30 DAY) </if>",
            "GROUP BY r.student_name, u.class_name ",
            "ORDER BY avgScore DESC, maxScore DESC, value DESC, totalScore DESC ",
            "LIMIT #{limit}",
            "</script>"})
    List<Map<String, Object>> ranking(@Param("limit") Integer limit, @Param("period") String period);

    /** 总览：各表数量 + 平均分 */
    @Select("SELECT " +
            "(SELECT COUNT(*) FROM sys_user WHERE is_deleted = 0) AS userCount, " +
            "(SELECT COUNT(*) FROM question WHERE is_deleted = 0) AS questionCount, " +
            "(SELECT COUNT(*) FROM paper WHERE is_deleted = 0) AS paperCount, " +
            "(SELECT COUNT(*) FROM exam_record WHERE status IN (1,2)) AS examCount, " +
            "(SELECT COUNT(*) FROM exam_answer) AS answerCount, " +
            "(SELECT ROUND(AVG(total_score)) FROM exam_record WHERE status IN (1,2)) AS avgScore")
    Map<String, Object> overview();

    /** 成绩趋势：每次已交卷考试的时间+分数 */
    @Select("SELECT DATE_FORMAT(submit_time, '%m-%d') AS name, total_score AS value " +
            "FROM exam_record WHERE status IN (1,2) AND submit_time IS NOT NULL " +
            "ORDER BY submit_time ASC LIMIT 20")
    List<StatItem> scoreTrend();

    /** 难度维度分析：每个难度档的题目数(value)与作答正确率(rate) */
    @Select("SELECT CASE q.difficulty WHEN 1 THEN '简单' WHEN 2 THEN '中等' WHEN 3 THEN '困难' ELSE '未知' END AS name, " +
            "COUNT(DISTINCT q.id) AS value, " +
            "CASE WHEN COUNT(ea.id) = 0 THEN 0 ELSE ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(ea.id)) END AS rate " +
            "FROM question q LEFT JOIN exam_answer ea ON ea.question_id = q.id " +
            "WHERE q.is_deleted = 0 GROUP BY q.difficulty ORDER BY q.difficulty")
    List<StatItem> difficultyAnalysis();

    /** 题型维度分析：每种题型的题目数(value)与作答正确率(rate) */
    @Select("SELECT CASE q.type WHEN 1 THEN '单选题' WHEN 2 THEN '多选题' WHEN 3 THEN '判断题' WHEN 4 THEN '简答题' ELSE '其他' END AS name, " +
            "COUNT(DISTINCT q.id) AS value, " +
            "CASE WHEN COUNT(ea.id) = 0 THEN 0 ELSE ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(ea.id)) END AS rate " +
            "FROM question q LEFT JOIN exam_answer ea ON ea.question_id = q.id " +
            "WHERE q.is_deleted = 0 GROUP BY q.type ORDER BY q.type")
    List<StatItem> typeAnalysis();

    /** 薄弱知识点诊断：作答次数>=2 且正确率<60% 的知识点，按正确率升序 */
    @Select("SELECT COALESCE(c.name, '未分类') AS name, COUNT(*) AS value, " +
            "ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) AS rate " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id AND q.is_deleted = 0 " +
            "LEFT JOIN question_category c ON q.category_id = c.id AND c.is_deleted = 0 " +
            "GROUP BY c.id, c.name HAVING COUNT(*) >= 2 AND rate < 60 ORDER BY rate ASC")
    List<StatItem> weakKnowledge();

    /** 知识点掌握趋势：按作答时间把每个知识点的作答分前后两半，对比正确率识别进步/退步；只统计作答>=4次的知识点 */
    @Select("SELECT knowledge, earlyRate, recentRate, (recentRate - earlyRate) AS delta, total FROM ( " +
            "SELECT knowledge, " +
            "ROUND(SUM(CASE WHEN replyNo <= half AND isCorrect = 1 THEN 1 ELSE 0 END) * 100.0 / SUM(CASE WHEN replyNo <= half THEN 1 ELSE 0 END)) AS earlyRate, " +
            "ROUND(SUM(CASE WHEN replyNo > half AND isCorrect = 1 THEN 1 ELSE 0 END) * 100.0 / SUM(CASE WHEN replyNo > half THEN 1 ELSE 0 END)) AS recentRate, " +
            "COUNT(*) AS total " +
            "FROM ( " +
            "SELECT COALESCE(c.name, '未分类') AS knowledge, ea.is_correct AS isCorrect, " +
            "ROW_NUMBER() OVER (PARTITION BY c.id ORDER BY er.submit_time, ea.id) AS replyNo, " +
            "FLOOR(COUNT(*) OVER (PARTITION BY c.id) / 2) AS half " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id AND q.is_deleted = 0 " +
            "JOIN exam_record er ON er.id = ea.record_id AND er.status IN (1,2) " +
            "LEFT JOIN question_category c ON q.category_id = c.id AND c.is_deleted = 0 " +
            ") t GROUP BY knowledge, half HAVING COUNT(*) >= 4 AND half >= 2 " +
            ") x ORDER BY delta ASC")
    List<Map<String, Object>> masteryTrend();
}
