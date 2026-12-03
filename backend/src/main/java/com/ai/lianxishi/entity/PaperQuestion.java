package com.ai.lianxishi.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/** 试卷-题目关联表（组卷结果） */
@Data
@TableName("paper_question")
public class PaperQuestion {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long paperId;
    private Long questionId;
    /** 题号顺序，从 1 开始 */
    private Integer sortOrder;
    /** 该题在本试卷中的分值 */
    private Integer score;
}
