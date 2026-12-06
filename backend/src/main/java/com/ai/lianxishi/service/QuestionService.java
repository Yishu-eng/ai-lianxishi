package com.ai.lianxishi.service;

import com.ai.lianxishi.common.QuestionQuery;
import com.ai.lianxishi.entity.Question;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.service.IService;

public interface QuestionService extends IService<Question> {

    /** 多条件分页查询题目 */
    IPage<Question> queryQuestions(QuestionQuery query);

    /** 新增题目 */
    Long createQuestion(Question question);

    /** 修改题目 */
    void updateQuestion(Question question);

    /** 删除题目 */
    void deleteQuestion(Long id);
}
