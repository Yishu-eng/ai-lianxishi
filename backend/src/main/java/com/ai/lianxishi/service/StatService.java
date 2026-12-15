package com.ai.lianxishi.service;

import com.ai.lianxishi.common.HotQuestion;
import com.ai.lianxishi.common.MasteryItem;
import com.ai.lianxishi.common.StatItem;

import java.util.List;
import java.util.Map;

public interface StatService {
    List<StatItem> knowledgeDistribution();
    List<StatItem> wrongDistribution();
    List<MasteryItem> knowledgeMastery();
    List<HotQuestion> hotQuestions(Integer limit);
    List<Map<String, Object>> ranking(Integer limit);
    /** 排行榜：period 支持 all/week/month */
    List<Map<String, Object>> ranking(Integer limit, String period);
    Map<String, Object> overview();
    List<StatItem> scoreTrend();
    List<StatItem> difficultyAnalysis();
    List<StatItem> typeAnalysis();
    List<StatItem> weakKnowledge();
    /** 知识点掌握趋势：前后半程正确率对比 */
    List<Map<String, Object>> masteryTrend();
    /** 手动刷新统计缓存，返回清除的缓存条数 */
    int refresh();
}
