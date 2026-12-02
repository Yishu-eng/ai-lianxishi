package com.ai.lianxishi.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("question")
public class Question {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long categoryId;
    private String title;
    /** 题型 1-单选 2-多选 3-判断 4-简答 */
    private Integer type;
    /** 难度 1-简单 2-中等 3-困难 */
    private Integer difficulty;
    private String optionsJson;
    private String answer;
    private String analysis;
    private Integer score;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
    @TableLogic
    private Integer isDeleted;
}
