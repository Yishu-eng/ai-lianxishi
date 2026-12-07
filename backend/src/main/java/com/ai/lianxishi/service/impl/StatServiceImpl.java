package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.HotQuestion;
import com.ai.lianxishi.common.MasteryItem;
import com.ai.lianxishi.common.StatItem;
import com.ai.lianxishi.mapper.StatMapper;
import com.ai.lianxishi.service.StatService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;

@Service
public class StatServiceImpl implements StatService {

    @Autowired
    private StatMapper statMapper;

    @Override public List<StatItem> knowledgeDistribution() { return statMapper.knowledgeDistribution(); }
    @Override public List<StatItem> wrongDistribution() { return statMapper.wrongDistribution(); }
    @Override public List<MasteryItem> knowledgeMastery() { return statMapper.knowledgeMastery(); }
    @Override public List<HotQuestion> hotQuestions(Integer limit) {
        return statMapper.hotQuestions(limit == null || limit <= 0 ? 10 : limit);
    }
    @Override public List<Map<String, Object>> ranking(Integer limit) {
        return statMapper.ranking(limit == null || limit <= 0 ? 10 : limit);
    }
    @Override public Map<String, Object> overview() { return statMapper.overview(); }
    @Override public List<StatItem> scoreTrend() { return statMapper.scoreTrend(); }
    @Override public List<StatItem> difficultyAnalysis() { return statMapper.difficultyAnalysis(); }
    @Override public List<StatItem> typeAnalysis() { return statMapper.typeAnalysis(); }
    @Override public List<StatItem> weakKnowledge() { return statMapper.weakKnowledge(); }
}
