package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.StatItem;
import com.ai.lianxishi.common.WrongBookSummary;
import com.ai.lianxishi.common.WrongQuestionItem;
import com.ai.lianxishi.mapper.WrongBookMapper;
import com.ai.lianxishi.service.WrongBookService;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.springframework.stereotype.Service;

import java.util.List;

/** 错题本业务逻辑：分页、筛选、掌握状态与知识点分布 */
@Service
public class WrongBookServiceImpl implements WrongBookService {

    private final WrongBookMapper wrongBookMapper;

    public WrongBookServiceImpl(WrongBookMapper wrongBookMapper) {
        this.wrongBookMapper = wrongBookMapper;
    }

    @Override
    public IPage<WrongQuestionItem> questions(String studentName, String knowledge, String status,
                                               Integer difficulty, String keyword, Integer pageNum, Integer pageSize) {
        int pn = (pageNum == null || pageNum < 1) ? 1 : pageNum;
        int ps = (pageSize == null || pageSize < 1) ? 10 : Math.min(pageSize, 100);
        String s = (status == null || status.isBlank()) ? "all" : status;

        Long total = wrongBookMapper.count(studentName, knowledge, s, difficulty, keyword);
        List<WrongQuestionItem> rows = wrongBookMapper.list(
                studentName, knowledge, s, difficulty, keyword, (pn - 1) * ps, ps);

        Page<WrongQuestionItem> page = new Page<>(pn, ps);
        page.setTotal(total == null ? 0 : total);
        page.setRecords(rows);
        return page;
    }

    @Override
    public WrongBookSummary summary(String studentName) {
        WrongBookSummary summary = wrongBookMapper.summary(studentName);
        return summary == null ? new WrongBookSummary() : summary;
    }

    @Override
    public List<StatItem> distribution(String studentName) {
        return wrongBookMapper.distribution(studentName);
    }

    @Override
    public List<WrongQuestionItem> priority(String studentName, Integer limit) {
        int n = (limit == null || limit <= 0) ? 10 : Math.min(limit, 50);
        return wrongBookMapper.priority(studentName, n);
    }
}
