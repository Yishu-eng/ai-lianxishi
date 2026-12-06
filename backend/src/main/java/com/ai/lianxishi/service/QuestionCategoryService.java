package com.ai.lianxishi.service;

import com.ai.lianxishi.entity.QuestionCategory;
import com.baomidou.mybatisplus.extension.service.IService;

import java.util.List;

public interface QuestionCategoryService extends IService<QuestionCategory> {

    /** 查询完整分类树（最多三级） */
    List<QuestionCategory> getTree();

    /** 新增分类，校验父节点存在且层级不超过三级 */
    Long createCategory(QuestionCategory category);

    /** 修改分类：校验父节点存在、层级不超三级、防止形成环 */
    void updateCategory(QuestionCategory category);

    /** 删除分类：存在子节点或关联题目时拒绝删除 */
    void deleteCategory(Long id);
}
