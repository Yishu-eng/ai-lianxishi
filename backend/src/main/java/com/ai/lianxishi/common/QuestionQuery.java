package com.ai.lianxishi.common;

import lombok.Data;

/**
 * 题目多条件查询参数。
 * controller 用 @ModelAttribute 绑定，service 层用 LambdaQueryWrapper 组装条件。
 */
@Data
public class QuestionQuery {
    private Integer pageNum = 1;
    private Integer pageSize = 10;
    /** 分类ID， null 或 0 表示不限 */
    private Long categoryId;
    /** 题型 1-单选 2-多选 3-判断 4-简答 */
    private Integer type;
    /** 难度 1-简单 2-中等 3-困难 */
    private Integer difficulty;
    /** 题干关键词（模糊匹配） */
    private String keyword;
}
