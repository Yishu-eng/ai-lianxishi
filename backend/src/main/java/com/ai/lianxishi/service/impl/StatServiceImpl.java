package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.HotQuestion;
import com.ai.lianxishi.common.MasteryItem;
import com.ai.lianxishi.common.StatItem;
import com.ai.lianxishi.mapper.StatMapper;
import com.ai.lianxishi.service.StatService;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.function.Supplier;

/**
 * 统计服务：全部聚合查询走 Redis 缓存。
 * 统计数据实时性要求低（做法是分钟级观察趋势，不是秒级交易），
 * 因此用 5 分钟 TTL 的旁路缓存：命中直接返回，未命中回源查库并回填。
 * 新增题目/作答后统计可能存在最长 5 分钟延迟，提供手动刷新接口即时失效。
 */
@Service
public class StatServiceImpl implements StatService {

    private static final String CACHE_PREFIX = "stat:";
    private static final long CACHE_TTL_MINUTES = 5;

    private final StatMapper statMapper;
    private final RedisTemplate<String, Object> redisTemplate;

    public StatServiceImpl(StatMapper statMapper, RedisTemplate<String, Object> redisTemplate) {
        this.statMapper = statMapper;
        this.redisTemplate = redisTemplate;
    }

    /** 旁路缓存通用方法：命中返回缓存，未命中回源并回填 */
    @SuppressWarnings("unchecked")
    private <T> T cached(String cacheKey, Supplier<T> loader) {
        String key = CACHE_PREFIX + cacheKey;
        Object value = redisTemplate.opsForValue().get(key);
        if (value != null) {
            return (T) value;
        }
        T loaded = loader.get();
        redisTemplate.opsForValue().set(key, loaded, CACHE_TTL_MINUTES, TimeUnit.MINUTES);
        return loaded;
    }

    @Override
    public List<StatItem> knowledgeDistribution() {
        return cached("knowledge-distribution", statMapper::knowledgeDistribution);
    }

    @Override
    public List<StatItem> wrongDistribution() {
        return cached("wrong-distribution", statMapper::wrongDistribution);
    }

    @Override
    public List<MasteryItem> knowledgeMastery() {
        return cached("knowledge-mastery", statMapper::knowledgeMastery);
    }

    @Override
    public List<HotQuestion> hotQuestions(Integer limit) {
        int n = (limit == null || limit <= 0) ? 10 : limit;
        return cached("hot-questions:" + n, () -> statMapper.hotQuestions(n));
    }

    @Override
    public List<Map<String, Object>> ranking(Integer limit) {
        return ranking(limit, "all");
    }

    @Override
    public List<Map<String, Object>> ranking(Integer limit, String period) {
        int n = (limit == null || limit <= 0) ? 10 : limit;
        String p = (period == null || period.isBlank()) ? "all" : period;
        return cached("ranking:" + n + ":" + p, () -> statMapper.ranking(n, p));
    }

    @Override
    public Map<String, Object> overview() {
        return cached("overview", statMapper::overview);
    }

    @Override
    public List<StatItem> scoreTrend() {
        return cached("score-trend", statMapper::scoreTrend);
    }

    @Override
    public List<StatItem> difficultyAnalysis() {
        return cached("difficulty-analysis", statMapper::difficultyAnalysis);
    }

    @Override
    public List<StatItem> typeAnalysis() {
        return cached("type-analysis", statMapper::typeAnalysis);
    }

    @Override
    public List<StatItem> weakKnowledge() {
        return cached("weak-knowledge", statMapper::weakKnowledge);
    }

    @Override
    public List<Map<String, Object>> masteryTrend() {
        return cached("mastery-trend", statMapper::masteryTrend);
    }

    /** 手动刷新：清除所有统计缓存（含不同 limit/period 组合），下次查询立即回源查库 */
    @Override
    public int refresh() {
        Set<String> keys = redisTemplate.keys(CACHE_PREFIX + "*");
        if (keys == null || keys.isEmpty()) {
            return 0;
        }
        Long deleted = redisTemplate.delete(keys);
        return deleted == null ? 0 : deleted.intValue();
    }
}
