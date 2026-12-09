package com.ai.lianxishi.common;

import lombok.Data;

import java.io.Serializable;

/** 错题本题目项：带历史错误次数、最近一次作答状态和掌握情况 */
@Data
public class WrongQuestionItem implements Serializable {
    private Long questionId;
    private String title;
    private Integer type;
    private Integer difficulty;
    private String optionsJson;
    private String correctAnswer;
    private String analysis;
    private String knowledge;
    private String studentAnswer;
    private Integer wrongCount;
    private Integer lastCorrect;      // 1=最近一次答对（已掌握），0=最近一次答错（未掌握）
    private String lastAnswerTime;
}
