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
    private Integer weeklyNew = 0;   // 近 7 天新产生的错题数
    private Integer repeatWrong = 0; // 错了 2 次及以上的题目数（顽固错题）
    private String topWeakKnowledge = ""; // 错题最集中的知识点，复习优先级最高
}
