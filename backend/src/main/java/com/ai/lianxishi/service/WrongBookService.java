package com.ai.lianxishi.service;

import com.ai.lianxishi.common.StatItem;
import com.ai.lianxishi.common.WrongBookSummary;
import com.ai.lianxishi.common.WrongQuestionItem;
import com.baomidou.mybatisplus.core.metadata.IPage;

import java.util.List;

public interface WrongBookService {
    IPage<WrongQuestionItem> questions(String studentName, String knowledge, String status,
                                       Integer difficulty, String keyword, Integer pageNum, Integer pageSize);
    WrongBookSummary summary(String studentName);
    List<StatItem> distribution(String studentName);
}
