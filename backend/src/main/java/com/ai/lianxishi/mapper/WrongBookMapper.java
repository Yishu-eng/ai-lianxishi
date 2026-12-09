package com.ai.lianxishi.mapper;

import com.ai.lianxishi.common.StatItem;
import com.ai.lianxishi.common.WrongBookSummary;
import com.ai.lianxishi.common.WrongQuestionItem;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;

/**
 * 错题本：按考生统计历史错题，并用“最近一次作答”判断是否已掌握。
 * studentName 为空时不过滤考生，供老师查看全班错题。
 */
@Mapper
public interface WrongBookMapper {

    @Select({"<script>",
            "SELECT q.id AS questionId, q.title AS title, q.type AS type, q.difficulty AS difficulty, ",
            "q.options_json AS optionsJson, q.answer AS correctAnswer, q.analysis AS analysis, ",
            "COALESCE(c.name, '未分类') AS knowledge, la.student_answer AS studentAnswer, ",
            "COUNT(ea.id) AS wrongCount, IFNULL(la.is_correct, 0) AS lastCorrect, ",
            "DATE_FORMAT(ler.submit_time, '%Y-%m-%d %H:%i') AS lastAnswerTime ",
            "FROM exam_answer ea ",
            "JOIN exam_record er ON er.id = ea.record_id AND er.status IN (1,2) ",
            "JOIN question q ON q.id = ea.question_id AND q.is_deleted = 0 ",
            "LEFT JOIN question_category c ON c.id = q.category_id AND c.is_deleted = 0 ",
            "LEFT JOIN exam_answer la ON la.id = ( ",
            "  SELECT MAX(e2.id) FROM exam_answer e2 JOIN exam_record er2 ON er2.id = e2.record_id ",
            "  WHERE e2.question_id = q.id ",
            "  <if test=\"studentName != null and studentName != ''\">AND er2.student_name = #{studentName} </if>",
            ") ",
            "LEFT JOIN exam_record ler ON ler.id = la.record_id ",
            "WHERE (ea.is_correct = 0 OR ea.is_correct IS NULL) ",
            "<if test=\"studentName != null and studentName != ''\">AND er.student_name = #{studentName} </if>",
            "<if test=\"knowledge != null and knowledge != ''\">AND COALESCE(c.name, '未分类') = #{knowledge} </if>",
            "<if test=\"difficulty != null\">AND q.difficulty = #{difficulty} </if>",
            "<if test=\"keyword != null and keyword != ''\">AND q.title LIKE CONCAT('%', #{keyword}, '%') </if>",
            "<if test=\"status == 'unmastered'\">AND IFNULL(la.is_correct, 0) = 0 </if>",
            "<if test=\"status == 'mastered'\">AND la.is_correct = 1 </if>",
            "GROUP BY q.id, q.title, q.type, q.difficulty, q.options_json, q.answer, q.analysis, c.name, ",
            "la.id, la.student_answer, la.is_correct, ler.submit_time ",
            "ORDER BY IFNULL(la.is_correct, 0) ASC, wrongCount DESC, la.id DESC ",
            "LIMIT #{offset}, #{size}",
            "</script>"})
    List<WrongQuestionItem> list(@Param("studentName") String studentName,
                                 @Param("knowledge") String knowledge,
                                 @Param("status") String status,
                                 @Param("difficulty") Integer difficulty,
                                 @Param("keyword") String keyword,
                                 @Param("offset") Integer offset,
                                 @Param("size") Integer size);

    @Select({"<script>",
            "SELECT COUNT(*) FROM ( ",
            "SELECT q.id ",
            "FROM exam_answer ea ",
            "JOIN exam_record er ON er.id = ea.record_id AND er.status IN (1,2) ",
            "JOIN question q ON q.id = ea.question_id AND q.is_deleted = 0 ",
            "LEFT JOIN question_category c ON c.id = q.category_id AND c.is_deleted = 0 ",
            "LEFT JOIN exam_answer la ON la.id = ( ",
            "  SELECT MAX(e2.id) FROM exam_answer e2 JOIN exam_record er2 ON er2.id = e2.record_id ",
            "  WHERE e2.question_id = q.id ",
            "  <if test=\"studentName != null and studentName != ''\">AND er2.student_name = #{studentName} </if>",
            ") ",
            "WHERE (ea.is_correct = 0 OR ea.is_correct IS NULL) ",
            "<if test=\"studentName != null and studentName != ''\">AND er.student_name = #{studentName} </if>",
            "<if test=\"knowledge != null and knowledge != ''\">AND COALESCE(c.name, '未分类') = #{knowledge} </if>",
            "<if test=\"difficulty != null\">AND q.difficulty = #{difficulty} </if>",
            "<if test=\"keyword != null and keyword != ''\">AND q.title LIKE CONCAT('%', #{keyword}, '%') </if>",
            "<if test=\"status == 'unmastered'\">AND IFNULL(la.is_correct, 0) = 0 </if>",
            "<if test=\"status == 'mastered'\">AND la.is_correct = 1 </if>",
            "GROUP BY q.id, la.is_correct ",
            ") t",
            "</script>"})
    Long count(@Param("studentName") String studentName,
               @Param("knowledge") String knowledge,
               @Param("status") String status,
               @Param("difficulty") Integer difficulty,
               @Param("keyword") String keyword);

    @Select({"<script>",
            "SELECT COALESCE(c.name, '未分类') AS name, COUNT(*) AS value ",
            "FROM exam_answer ea ",
            "JOIN exam_record er ON er.id = ea.record_id AND er.status IN (1,2) ",
            "JOIN question q ON q.id = ea.question_id AND q.is_deleted = 0 ",
            "LEFT JOIN question_category c ON c.id = q.category_id AND c.is_deleted = 0 ",
            "WHERE (ea.is_correct = 0 OR ea.is_correct IS NULL) ",
            "<if test=\"studentName != null and studentName != ''\">AND er.student_name = #{studentName} </if>",
            "GROUP BY c.id, c.name ORDER BY value DESC",
            "</script>"})
    List<StatItem> distribution(@Param("studentName") String studentName);

    @Select({"<script>",
            "SELECT COUNT(*) AS total, ",
            "SUM(CASE WHEN t.lastCorrect = 1 THEN 1 ELSE 0 END) AS mastered, ",
            "SUM(CASE WHEN t.lastCorrect = 0 OR t.lastCorrect IS NULL THEN 1 ELSE 0 END) AS unmastered, ",
            "COUNT(DISTINCT t.knowledge) AS knowledgeCount ",
            "FROM ( ",
            "SELECT q.id, COALESCE(c.name, '未分类') AS knowledge, IFNULL(la.is_correct, 0) AS lastCorrect ",
            "FROM exam_answer ea ",
            "JOIN exam_record er ON er.id = ea.record_id AND er.status IN (1,2) ",
            "JOIN question q ON q.id = ea.question_id AND q.is_deleted = 0 ",
            "LEFT JOIN question_category c ON c.id = q.category_id AND c.is_deleted = 0 ",
            "LEFT JOIN exam_answer la ON la.id = ( ",
            "  SELECT MAX(e2.id) FROM exam_answer e2 JOIN exam_record er2 ON er2.id = e2.record_id ",
            "  WHERE e2.question_id = q.id ",
            "  <if test=\"studentName != null and studentName != ''\">AND er2.student_name = #{studentName} </if>",
            ") ",
            "WHERE (ea.is_correct = 0 OR ea.is_correct IS NULL) ",
            "<if test=\"studentName != null and studentName != ''\">AND er.student_name = #{studentName} </if>",
            "GROUP BY q.id, c.name, la.is_correct ",
            ") t",
            "</script>"})
    WrongBookSummary summary(@Param("studentName") String studentName);
}
