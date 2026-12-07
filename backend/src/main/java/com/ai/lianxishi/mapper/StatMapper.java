package com.ai.lianxishi.mapper;

import com.ai.lianxishi.common.HotQuestion;
import com.ai.lianxishi.common.MasteryItem;
import com.ai.lianxishi.common.StatItem;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

import java.util.List;
import java.util.Map;

/**
 * 统计专用 Mapper：全部只读聚合 SQL。
 * 知识点 = question_category.name（题目按 category_id 归属）。
 */
@Mapper
public interface StatMapper {

    /** 知识点题目分布：每个分类的题目数量 */
    @Select("SELECT c.name AS name, COUNT(q.id) AS value " +
            "FROM question_category c LEFT JOIN question q ON q.category_id = c.id AND q.is_deleted = 0 " +
            "WHERE c.is_deleted = 0 GROUP BY c.id, c.name ORDER BY value DESC")
    List<StatItem> knowledgeDistribution();

    /** 错题分布：按知识点统计答错次数 */
    @Select("SELECT c.name AS name, COUNT(*) AS value " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id " +
            "LEFT JOIN question_category c ON q.category_id = c.id " +
            "WHERE ea.is_correct = 0 OR ea.is_correct IS NULL " +
            "GROUP BY c.id, c.name ORDER BY value DESC")
    List<StatItem> wrongDistribution();

    /** 知识点掌握度：按知识点统计 作答次数/答对次数/掌握度 */
    @Select("SELECT c.name AS knowledge, COUNT(*) AS total, " +
            "SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) AS correct, " +
            "ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) AS mastery " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id " +
            "LEFT JOIN question_category c ON q.category_id = c.id " +
            "GROUP BY c.id, c.name ORDER BY mastery ASC")
    List<MasteryItem> knowledgeMastery();

    /** 热门题目：按作答次数 TOP N，带正确率 */
    @Select("SELECT q.id AS questionId, q.title AS title, c.name AS knowledge, " +
            "COUNT(ea.id) AS answerCount, " +
            "SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) AS correctCount, " +
            "ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(ea.id)) AS correctRate " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id " +
            "LEFT JOIN question_category c ON q.category_id = c.id " +
            "WHERE q.is_deleted = 0 " +
            "GROUP BY q.id, q.title, c.name ORDER BY answerCount DESC LIMIT #{limit}")
    List<HotQuestion> hotQuestions(Integer limit);

    /** 考试排行榜：按考生汇总 参考次数/平均分/最高分 */
    @Select("SELECT student_name AS name, COUNT(*) AS value, " +
            "ROUND(AVG(total_score)) AS avgScore, MAX(total_score) AS maxScore " +
            "FROM exam_record WHERE status = 1 GROUP BY student_name ORDER BY avgScore DESC LIMIT #{limit}")
    List<Map<String, Object>> ranking(Integer limit);

    /** 总览：各表数量 + 平均分 */
    @Select("SELECT " +
            "(SELECT COUNT(*) FROM sys_user WHERE is_deleted = 0) AS userCount, " +
            "(SELECT COUNT(*) FROM question WHERE is_deleted = 0) AS questionCount, " +
            "(SELECT COUNT(*) FROM paper WHERE is_deleted = 0) AS paperCount, " +
            "(SELECT COUNT(*) FROM exam_record WHERE status = 1) AS examCount, " +
            "(SELECT COUNT(*) FROM exam_answer) AS answerCount, " +
            "(SELECT ROUND(AVG(total_score)) FROM exam_record WHERE status = 1) AS avgScore")
    Map<String, Object> overview();

    /** 成绩趋势：每次已交卷考试的时间+分数 */
    @Select("SELECT DATE_FORMAT(submit_time, '%m-%d') AS name, total_score AS value " +
            "FROM exam_record WHERE status = 1 AND submit_time IS NOT NULL " +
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
    @Select("SELECT c.name AS name, COUNT(*) AS value, " +
            "ROUND(SUM(CASE WHEN ea.is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) AS rate " +
            "FROM exam_answer ea JOIN question q ON ea.question_id = q.id " +
            "JOIN question_category c ON q.category_id = c.id " +
            "WHERE c.is_deleted = 0 AND ea.question_id IN (SELECT id FROM question WHERE is_deleted = 0) " +
            "GROUP BY c.id, c.name HAVING COUNT(*) >= 2 AND rate < 60 ORDER BY rate ASC")
    List<StatItem> weakKnowledge();
}
