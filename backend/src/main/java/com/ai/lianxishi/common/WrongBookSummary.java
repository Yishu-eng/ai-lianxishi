package com.ai.lianxishi.common;

import lombok.Data;

import java.io.Serializable;

/** 错题本概览卡片 */
@Data
public class WrongBookSummary implements Serializable {
    private Integer total = 0;       // 至少错过一次的题目数
    private Integer unmastered = 0;  // 最近一次仍未答对
    private Integer mastered = 0;    // 最近一次已答对
    private Integer knowledgeCount = 0; // 涉及知识点数
}
