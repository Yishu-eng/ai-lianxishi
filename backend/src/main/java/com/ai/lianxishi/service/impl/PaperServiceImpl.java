package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.BizException;
import com.ai.lianxishi.common.PaperCreateRequest;
import com.ai.lianxishi.common.PaperDetail;
import com.ai.lianxishi.common.PaperRandomRequest;
import com.ai.lianxishi.entity.Paper;
import com.ai.lianxishi.entity.PaperQuestion;
import com.ai.lianxishi.entity.Question;
import com.ai.lianxishi.mapper.PaperMapper;
import com.ai.lianxishi.mapper.PaperQuestionMapper;
import com.ai.lianxishi.mapper.QuestionMapper;
import com.ai.lianxishi.service.PaperService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 试卷业务逻辑：手工组卷、按比例随机抽题、总分校验。
 * 全部业务规则放在 service.impl，controller 只收参调用；mapper 只做数据访问。
 */
@Service
public class PaperServiceImpl extends ServiceImpl<PaperMapper, Paper> implements PaperService {

    private final QuestionMapper questionMapper;
    private final PaperQuestionMapper paperQuestionMapper;

    public PaperServiceImpl(QuestionMapper questionMapper, PaperQuestionMapper paperQuestionMapper) {
        this.questionMapper = questionMapper;
        this.paperQuestionMapper = paperQuestionMapper;
    }

    @Override
    public IPage<Paper> queryPapers(Integer pageNum, Integer pageSize, Integer status) {
        int pn = (pageNum == null || pageNum < 1) ? 1 : pageNum;
        int ps = (pageSize == null || pageSize < 1) ? 10 : Math.min(pageSize, 200);
        LambdaQueryWrapper<Paper> wrapper = new LambdaQueryWrapper<>();
        if (status != null && (status == 0 || status == 1)) {
            wrapper.eq(Paper::getStatus, status);
        }
        wrapper.orderByDesc(Paper::getCreateTime);
        return baseMapper.selectPage(new Page<>(pn, ps), wrapper);
    }

    @Override
    public PaperDetail getDetail(Long paperId) {
        Paper paper = baseMapper.selectById(paperId);
        if (paper == null) {
            throw new BizException("试卷不存在");
        }
        PaperDetail detail = new PaperDetail();
        detail.setId(paper.getId());
        detail.setName(paper.getName());
        detail.setTotalScore(paper.getTotalScore());
        detail.setQuestionCount(paper.getQuestionCount());
        detail.setStatus(paper.getStatus());

        List<PaperQuestion> links = paperQuestionMapper.selectList(
                new LambdaQueryWrapper<PaperQuestion>()
                        .eq(PaperQuestion::getPaperId, paperId)
                        .orderByAsc(PaperQuestion::getSortOrder));
        if (links.isEmpty()) {
            return detail;
        }
        List<Long> questionIds = links.stream().map(PaperQuestion::getQuestionId).collect(Collectors.toList());
        Map<Long, Question> questionMap = questionMapper.selectBatchIds(questionIds).stream()
                .collect(Collectors.toMap(Question::getId, Function.identity(), (a, b) -> a));
        for (PaperQuestion link : links) {
            Question q = questionMap.get(link.getQuestionId());
            if (q == null) {
                continue; // 题目被单独删除，跳过，不影响试卷头信息
            }
            PaperDetail.PaperQuestionVO vo = new PaperDetail.PaperQuestionVO();
            vo.setQuestionId(q.getId());
            vo.setSortOrder(link.getSortOrder());
            vo.setScore(link.getScore());
            vo.setTitle(q.getTitle());
            vo.setType(q.getType());
            vo.setDifficulty(q.getDifficulty());
            vo.setOptionsJson(q.getOptionsJson());
            vo.setAnswer(q.getAnswer());
            vo.setAnalysis(q.getAnalysis());
            detail.getQuestions().add(vo);
        }
        return detail;
    }

    @Transactional(rollbackFor = Exception.class)
    @Override
    public Long createManual(PaperCreateRequest request) {
        if (request == null || !StringUtils.hasText(request.getName())) {
            throw new BizException("试卷名称不能为空");
        }
        Integer totalScore = request.getTotalScore();
        if (totalScore == null || totalScore <= 0) {
            throw new BizException("试卷总分必须大于0");
        }
        List<PaperCreateRequest.Item> items = request.getItems();
        if (items == null || items.isEmpty()) {
            throw new BizException("组卷题目不能为空");
        }

        Set<Long> distinctIds = new HashSet<>();
        long scoreSum = 0L;
        for (PaperCreateRequest.Item item : items) {
            if (item == null || item.getQuestionId() == null) {
                throw new BizException("题目ID不能为空");
            }
            if (!distinctIds.add(item.getQuestionId())) {
                throw new BizException("同一试卷中题目不能重复：题目ID=" + item.getQuestionId());
            }
            if (item.getScore() == null || item.getScore() <= 0) {
                throw new BizException("每题分值必须大于0");
            }
            scoreSum += item.getScore();
        }
        if (scoreSum != totalScore.longValue()) {
            throw new BizException("总分校验失败：题目分值合计" + scoreSum + "，设定总分" + totalScore);
        }
        List<Question> exists = questionMapper.selectBatchIds(new ArrayList<>(distinctIds));
        if (exists.size() != distinctIds.size()) {
            throw new BizException("存在不存在或已删除的题目，请检查题目ID");
        }

        Paper paper = new Paper();
        paper.setName(request.getName().trim());
        paper.setTotalScore(totalScore);
        paper.setQuestionCount(items.size());
        paper.setStatus(0);
        baseMapper.insert(paper);

        int order = 1;
        for (PaperCreateRequest.Item item : items) {
            PaperQuestion link = new PaperQuestion();
            link.setPaperId(paper.getId());
            link.setQuestionId(item.getQuestionId());
            link.setSortOrder(order++);
            link.setScore(item.getScore());
            paperQuestionMapper.insert(link);
        }
        return paper.getId();
    }

    @Transactional(rollbackFor = Exception.class)
    @Override
    public Long createRandom(PaperRandomRequest request) {
        if (request == null || !StringUtils.hasText(request.getName())) {
            throw new BizException("试卷名称不能为空");
        }
        Integer totalScore = request.getTotalScore();
        Integer count = request.getCount();
        if (totalScore == null || totalScore <= 0) {
            throw new BizException("试卷总分必须大于0");
        }
        if (count == null || count <= 0) {
            throw new BizException("抽题数量必须大于0");
        }
        if (totalScore < count) {
            throw new BizException("总分不能少于题量（每题至少1分）");
        }
        int[] weights = {
                positiveOrDefault(request.getEasyRatio(), 5),
                positiveOrDefault(request.getMediumRatio(), 3),
                positiveOrDefault(request.getHardRatio(), 2)
        };
        int weightSum = weights[0] + weights[1] + weights[2];
        int[] counts = allocateCounts(count, weights, weightSum);

        List<Question> picked = new ArrayList<>();
        for (int difficulty = 1; difficulty <= 3; difficulty++) {
            int need = counts[difficulty - 1];
            if (need == 0) {
                continue;
            }
            List<Question> pool = questionMapper.selectList(new LambdaQueryWrapper<Question>()
                    .eq(Question::getDifficulty, difficulty)
                    .select(Question::getId, Question::getTitle, Question::getType,
                            Question::getDifficulty, Question::getOptionsJson,
                            Question::getAnswer, Question::getAnalysis, Question::getScore));
            Collections.shuffle(pool);
            if (pool.size() < need) {
                throw new BizException("题库中难度" + difficulty + "的题目不足：需要"
                        + need + "道，实际" + pool.size() + "道，请补充题库或调整比例");
            }
            picked.addAll(pool.subList(0, need));
        }

        Set<Long> distinct = new HashSet<>();
        for (Question q : picked) {
            if (!distinct.add(q.getId())) {
                throw new BizException("随机抽题出现重复题目，已终止组卷");
            }
        }

        // 整数分配分值：base 分 + 前 remainder 题各加 1 分，总和精确等于设定总分，无浮点误差
        int baseScore = totalScore / picked.size();
        int remainder = totalScore % picked.size();

        Paper paper = new Paper();
        paper.setName(request.getName().trim());
        paper.setTotalScore(totalScore);
        paper.setQuestionCount(picked.size());
        paper.setStatus(0);
        baseMapper.insert(paper);

        int order = 1;
        for (Question q : picked) {
            PaperQuestion link = new PaperQuestion();
            link.setPaperId(paper.getId());
            link.setQuestionId(q.getId());
            link.setSortOrder(order);
            link.setScore(baseScore + (order <= remainder ? 1 : 0));
            paperQuestionMapper.insert(link);
            order++;
        }
        return paper.getId();
    }

    @Transactional(rollbackFor = Exception.class)
    @Override
    public void publish(Long paperId) {
        Paper paper = baseMapper.selectById(paperId);
        if (paper == null) {
            throw new BizException("试卷不存在");
        }
        if (paper.getStatus() != null && paper.getStatus() == 1) {
            throw new BizException("试卷已发布，不能重复发布");
        }
        Long count = paperQuestionMapper.selectCount(
                new LambdaQueryWrapper<PaperQuestion>().eq(PaperQuestion::getPaperId, paperId));
        if (count == null || count == 0) {
            throw new BizException("试卷没有题目，不能发布");
        }
        paper.setStatus(1);
        baseMapper.updateById(paper);
    }

    @Transactional(rollbackFor = Exception.class)
    @Override
    public void deletePaper(Long paperId) {
        Paper paper = baseMapper.selectById(paperId);
        if (paper == null) {
            throw new BizException("试卷不存在");
        }
        paperQuestionMapper.delete(new LambdaQueryWrapper<PaperQuestion>()
                .eq(PaperQuestion::getPaperId, paperId));
        baseMapper.deleteById(paperId);
    }

    /** 权重按比例分配题量：先整数除法，再把余数按小数部分从大到小分配，保证各难度题量之和精确等于总题量 */
    private static int[] allocateCounts(int total, int[] weights, int weightSum) {
        int[] base = new int[3];
        int[] rem = new int[3];
        for (int i = 0; i < 3; i++) {
            long product = (long) total * weights[i];
            base[i] = (int) (product / weightSum);
            rem[i] = (int) (product % weightSum);
        }
        int left = total - (base[0] + base[1] + base[2]);
        Integer[] order = {0, 1, 2};
        Arrays.sort(order, (a, b) -> Integer.compare(rem[b], rem[a]));
        for (int i = 0; i < left; i++) {
            base[order[i]]++;
        }
        return base;
    }

    private static int positiveOrDefault(Integer value, int defaultValue) {
        return (value == null || value <= 0) ? defaultValue : value;
    }
}
