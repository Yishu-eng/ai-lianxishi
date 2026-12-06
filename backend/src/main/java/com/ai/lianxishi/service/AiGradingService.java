package com.ai.lianxishi.service;

import com.ai.lianxishi.common.AiGradeResult;
import com.ai.lianxishi.entity.Question;

/**
 * AI 判卷服务：主观题语义评分 + 评语生成。
 * 配置了大模型 key 时走真 AI，否则自动降级到本地语义判卷。
 */
public interface AiGradingService {

    /**
     * 对一道主观题判卷
     *
     * @param question  题目（含题干、标准答案要点、解析）
     * @param studentAnswer 学生答案
     * @param maxScore  本题满分
     * @return 判卷结果（得分、是否正确、评语、引擎）
     */
    AiGradeResult grade(Question question, String studentAnswer, int maxScore);

    /** 当前使用的判卷引擎名称，供前端展示 */
    String engineName();
}
