package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.QuestionQuery;
import com.ai.lianxishi.entity.Question;
import com.ai.lianxishi.mapper.QuestionMapper;
import com.ai.lianxishi.service.QuestionService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

@Service
public class QuestionServiceImpl extends ServiceImpl<QuestionMapper, Question> implements QuestionService {

    @Override
    public IPage<Question> queryQuestions(QuestionQuery query) {
        // 分页参数边界保护：防止 pageNum=0 或 pageSize 过大
        int pageNum = query.getPageNum() == null || query.getPageNum() < 1 ? 1 : query.getPageNum();
        int pageSize = query.getPageSize() == null || query.getPageSize() < 1 ? 10 : query.getPageSize();
        pageSize = Math.min(pageSize, 200);

        Page<Question> page = new Page<>(pageNum, pageSize);

        LambdaQueryWrapper<Question> wrapper = new LambdaQueryWrapper<>();
        // 每个条件都判空才拼接，避免前端传 0 或空串导致误筛
        if (query.getCategoryId() != null && query.getCategoryId() > 0) {
            wrapper.eq(Question::getCategoryId, query.getCategoryId());
        }
        if (query.getType() != null && query.getType() > 0) {
            wrapper.eq(Question::getType, query.getType());
        }
        if (query.getDifficulty() != null && query.getDifficulty() > 0) {
            wrapper.eq(Question::getDifficulty, query.getDifficulty());
        }
        if (StringUtils.hasText(query.getKeyword())) {
            wrapper.like(Question::getTitle, query.getKeyword());
        }
        wrapper.orderByDesc(Question::getCreateTime);

        return baseMapper.selectPage(page, wrapper);
    }

    @Override
    public Long createQuestion(Question question) {
        baseMapper.insert(question);
        return question.getId();
    }

    @Override
    public void updateQuestion(Question question) {
        if (question == null || question.getId() == null) {
            throw new IllegalArgumentException("题目ID不能为空");
        }
        Question exist = baseMapper.selectById(question.getId());
        if (exist == null) {
            throw new IllegalArgumentException("题目不存在: " + question.getId());
        }
        // 创建时间与逻辑删除标记不允许被前端覆盖
        question.setCreateTime(exist.getCreateTime());
        question.setIsDeleted(exist.getIsDeleted());
        baseMapper.updateById(question);
    }

    @Override
    public void deleteQuestion(Long id) {
        baseMapper.deleteById(id);
    }
}
