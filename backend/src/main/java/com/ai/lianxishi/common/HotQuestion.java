package com.ai.lianxishi.common;

import lombok.Data;
import java.io.Serializable;

/** 热门题目推荐 */
@Data
public class HotQuestion implements Serializable {
    private Long questionId;
    private String title;
    private String knowledge;
    private Integer answerCount;   // 作答次数
    private Integer correctCount;  // 答对次数
    private Integer correctRate;   // 正确率百分比
    private Integer type;          // 题型
    private Integer difficulty;    // 难度
    private String reason;         // 推荐理由
}
