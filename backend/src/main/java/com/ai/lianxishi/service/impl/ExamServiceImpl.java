package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.AiGradeResult;
import com.ai.lianxishi.common.BizException;
import com.ai.lianxishi.common.ExamResult;
import com.ai.lianxishi.common.ExamStartRequest;
import com.ai.lianxishi.common.ExamSubmitRequest;
import com.ai.lianxishi.entity.ExamAnswer;
import com.ai.lianxishi.entity.ExamRecord;
import com.ai.lianxishi.entity.Paper;
import com.ai.lianxishi.entity.PaperQuestion;
import com.ai.lianxishi.entity.Question;
import com.ai.lianxishi.mapper.ExamAnswerMapper;
import com.ai.lianxishi.mapper.ExamRecordMapper;
import com.ai.lianxishi.mapper.PaperMapper;
import com.ai.lianxishi.mapper.PaperQuestionMapper;
import com.ai.lianxishi.mapper.QuestionMapper;
import com.ai.lianxishi.service.AiGradingService;
import com.ai.lianxishi.service.ExamService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 考试与自动判卷：开始考试、防重复开考、限时超时、事务交卷。
 * 判卷规则：1/2/3 客观题精确匹配；4 主观题走 AI 语义判卷（大模型优先，本地语义降级），全程整数运算。
 */
@Service
public class ExamServiceImpl extends ServiceImpl<ExamRecordMapper, ExamRecord> implements ExamService {

    private final PaperMapper paperMapper;
    private final PaperQuestionMapper paperQuestionMapper;
    private final QuestionMapper questionMapper;
    private final ExamAnswerMapper examAnswerMapper;
    private final AiGradingService aiGradingService;

    public ExamServiceImpl(PaperMapper paperMapper, PaperQuestionMapper paperQuestionMapper,
                           QuestionMapper questionMapper, ExamAnswerMapper examAnswerMapper,
                           AiGradingService aiGradingService) {
        this.paperMapper = paperMapper;
        this.paperQuestionMapper = paperQuestionMapper;
        this.questionMapper = questionMapper;
        this.examAnswerMapper = examAnswerMapper;
        this.aiGradingService = aiGradingService;
    }

    @Transactional(rollbackFor = Exception.class)
    @Override
    public Long startExam(ExamStartRequest request) {
        if (request == null || request.getPaperId() == null) {
            throw new BizException("试卷ID不能为空");
        }
        if (!StringUtils.hasText(request.getStudentName())) {
            throw new BizException("考生姓名不能为空");
        }
        Paper paper = paperMapper.selectById(request.getPaperId());
        if (paper == null || (paper.getStatus() != null && paper.getStatus() == 0)) {
            throw new BizException("试卷不存在或未发布，不能开考");
        }

        // 同一考生 + 同一试卷，存在进行中的记录就拒绝，防止重复开考
        Long inProgress = baseMapper.selectCount(new LambdaQueryWrapper<ExamRecord>()
                .eq(ExamRecord::getPaperId, request.getPaperId())
                .eq(ExamRecord::getStudentName, request.getStudentName().trim())
                .eq(ExamRecord::getStatus, 0));
        if (inProgress != null && inProgress > 0) {
            throw new BizException("该考生已有一场进行中的考试，不能重复开考");
        }

        int duration = (request.getDurationMinutes() == null || request.getDurationMinutes() <= 0)
                ? 60 : request.getDurationMinutes();

        ExamRecord record = new ExamRecord();
        record.setPaperId(paper.getId());
        record.setExamName(paper.getName());
        record.setStudentName(request.getStudentName().trim());
        record.setStartTime(LocalDateTime.now());
        record.setDurationMinutes(duration);
        record.setTotalScore(paper.getTotalScore());
        record.setObjectiveScore(0);
        record.setSubjectiveScore(0);
        record.setStatus(0);
        baseMapper.insert(record);
        return record.getId();
    }

    @Override
    public IPage<ExamRecord> queryRecords(Integer pageNum, Integer pageSize, String studentName, Integer status) {
        int pn = (pageNum == null || pageNum < 1) ? 1 : pageNum;
        int ps = (pageSize == null || pageSize < 1) ? 10 : Math.min(pageSize, 200);
        LambdaQueryWrapper<ExamRecord> wrapper = new LambdaQueryWrapper<>();
        if (StringUtils.hasText(studentName)) {
            wrapper.eq(ExamRecord::getStudentName, studentName.trim());
        }
        if (status != null && status >= 0 && status <= 2) {
            wrapper.eq(ExamRecord::getStatus, status);
        }
        wrapper.orderByDesc(ExamRecord::getStartTime);
        return baseMapper.selectPage(new Page<>(pn, ps), wrapper);
    }

    @Override
    public ExamRecord getRecord(Long recordId) {
        ExamRecord record = baseMapper.selectById(recordId);
        if (record == null) {
            throw new BizException("考试记录不存在");
        }
        return record;
    }

    @Transactional(rollbackFor = Exception.class)
    @Override
    public ExamResult submitExam(ExamSubmitRequest request) {
        if (request == null || request.getRecordId() == null) {
            throw new BizException("考试记录ID不能为空");
        }
        ExamRecord record = baseMapper.selectById(request.getRecordId());
        if (record == null) {
            throw new BizException("考试记录不存在");
        }
        if (record.getStatus() != 0) {
            throw new BizException("该考试已交卷，不能重复提交");
        }

        // 超时判定：开始时间 + 限时 < 提交时刻。超时仍记录成绩，但标记 status=2。
        LocalDateTime now = LocalDateTime.now();
        boolean timeout = now.isAfter(record.getStartTime().plusMinutes(record.getDurationMinutes()));

        List<PaperQuestion> links = paperQuestionMapper.selectList(
                new LambdaQueryWrapper<PaperQuestion>()
                        .eq(PaperQuestion::getPaperId, record.getPaperId())
                        .orderByAsc(PaperQuestion::getSortOrder));
        if (links.isEmpty()) {
            throw new BizException("试卷没有题目，无法判卷");
        }
        Map<Long, Integer> maxScoreMap = new HashMap<>();
        for (PaperQuestion link : links) {
            maxScoreMap.put(link.getQuestionId(), link.getScore());
        }
        List<Question> questions = questionMapper.selectBatchIds(new ArrayList<>(maxScoreMap.keySet()));
        Map<Long, Question> questionMap = new HashMap<>();
        for (Question q : questions) {
            questionMap.put(q.getId(), q);
        }

        List<ExamSubmitRequest.AnswerItem> answers = request.getAnswers();
        if (answers == null) {
            answers = new ArrayList<>();
        }
        Set<Long> submittedIds = new HashSet<>();
        for (ExamSubmitRequest.AnswerItem item : answers) {
            if (item == null || item.getQuestionId() == null || !maxScoreMap.containsKey(item.getQuestionId())) {
                throw new BizException("提交的题目不属于本试卷，已终止交卷");
            }
            if (!submittedIds.add(item.getQuestionId())) {
                throw new BizException("同一题目重复提交，已终止交卷");
            }
        }

        ExamResult result = new ExamResult();
        result.setRecordId(record.getId());
        result.setStudentName(record.getStudentName());
        result.setTimeout(timeout);

        int objectiveScore = 0;
        int subjectiveScore = 0;
        List<ExamAnswer> answerRows = new ArrayList<>();

        for (ExamSubmitRequest.AnswerItem item : answers) {
            Question q = questionMap.get(item.getQuestionId());
            if (q == null) {
                continue; // 题目已被单独删除，跳过
            }
            int maxScore = maxScoreMap.get(item.getQuestionId());
            String studentAnswer = item.getStudentAnswer() == null ? "" : item.getStudentAnswer().trim();
            ExamResult.AnswerResult detail = new ExamResult.AnswerResult();
            detail.setQuestionId(q.getId());
            detail.setStudentAnswer(studentAnswer);
            detail.setCorrectAnswer(q.getAnswer());
            detail.setType(q.getType());
            detail.setMaxScore(maxScore);

            ExamAnswer row = new ExamAnswer();
            row.setRecordId(record.getId());
            row.setQuestionId(q.getId());
            row.setStudentAnswer(studentAnswer);
            row.setCorrectAnswer(q.getAnswer());

            if (isObjective(q.getType())) {
                boolean correct = normalize(studentAnswer).equals(normalize(q.getAnswer()));
                int score = correct ? maxScore : 0;
                objectiveScore += score;
                detail.setCorrect(correct);
                detail.setScore(score);
                detail.setComment(correct ? "客观题答案精确匹配，判分正确" : "客观题答案不匹配");
                detail.setEngine("rule");
                row.setIsCorrect(correct ? 1 : 0);
                row.setScore(score);
                row.setAiComment(detail.getComment());
            } else {
                // 主观题：交给 AI 判卷服务（大模型语义判卷优先，失败自动降级本地语义判卷）
                AiGradeResult ai = aiGradingService.grade(q, studentAnswer, maxScore);
                int score = ai.getScore();
                subjectiveScore += score;
                detail.setCorrect(ai.getCorrect());
                detail.setScore(score);
                detail.setComment(ai.getComment());
                detail.setEngine(ai.getEngine());
                row.setIsCorrect(ai.getCorrect() ? 1 : 0);
                row.setScore(score);
                row.setAiComment(ai.getComment());
            }
            result.getDetails().add(detail);
            answerRows.add(row);
        }

        // 未作答的题按 0 分计，明细里补一条，便于核对
        for (PaperQuestion link : links) {
            if (!submittedIds.contains(link.getQuestionId())) {
                Question q = questionMap.get(link.getQuestionId());
                if (q == null) {
                    continue;
                }
                ExamResult.AnswerResult detail = new ExamResult.AnswerResult();
                detail.setQuestionId(q.getId());
                detail.setStudentAnswer("");
                detail.setCorrectAnswer(q.getAnswer());
                detail.setType(q.getType());
                detail.setCorrect(false);
                detail.setScore(0);
                detail.setMaxScore(link.getScore());
                detail.setComment("未作答");
                detail.setEngine("rule");
                result.getDetails().add(detail);

                ExamAnswer row = new ExamAnswer();
                row.setRecordId(record.getId());
                row.setQuestionId(q.getId());
                row.setStudentAnswer("");
                row.setCorrectAnswer(q.getAnswer());
                row.setIsCorrect(0);
                row.setScore(0);
                row.setAiComment("未作答");
                answerRows.add(row);
            }
        }

        record.setSubmitTime(now);
        // 交卷时写回实际得分：total_score 在开考时暂存试卷满分，排行榜/总览/趋势都按实际得分统计，
        // 若此处不覆盖，所有同卷考生的成绩都会显示成卷面满分，排名失去意义。
        record.setTotalScore(objectiveScore + subjectiveScore);
        record.setObjectiveScore(objectiveScore);
        record.setSubjectiveScore(subjectiveScore);
        record.setStatus(timeout ? 2 : 1);
        if (timeout) {
            record.setAiComment("超时提交，已按实际作答判卷（引擎：" + aiGradingService.engineName() + "）");
        } else {
            record.setAiComment("判卷完成，引擎：" + aiGradingService.engineName());
        }
        baseMapper.updateById(record);
        for (ExamAnswer row : answerRows) {
            examAnswerMapper.insert(row);
        }

        result.setObjectiveScore(objectiveScore);
        result.setSubjectiveScore(subjectiveScore);
        result.setTotalScore(objectiveScore + subjectiveScore);
        result.setStatus(record.getStatus());
        return result;
    }

    private static boolean isObjective(Integer type) {
        return type != null && (type == 1 || type == 2 || type == 3);
    }

    /** 客观题答案归一化：去所有空白 + 转大写，忽略大小写与空格差异 */
    private static String normalize(String answer) {
        return answer == null ? "" : answer.replaceAll("\\s+", "").toUpperCase();
    }

}
